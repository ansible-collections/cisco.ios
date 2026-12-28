# -*- coding: utf-8 -*-
# Copyright 2026 Red Hat
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The ios_track_objects config file.
It is in this file where the current configuration (as dict)
is compared to the provided configuration (as dict) and the command set
necessary to bring the current configuration to its desired end-state is
created.
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from copy import deepcopy

from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.rm_base.resource_module import (
    ResourceModule,
)
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.utils import (
    dict_merge,
)

from ansible_collections.cisco.ios.plugins.module_utils.network.ios.facts.facts import (
    Facts,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.rm_templates.track_objects import (
    TrackObjectsTemplate,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.utils.utils import (
    normalize_interface,
)


TYPES = ("interface", "ip_sla", "ip_route", "boolean_list")


def _type(obj):
    """The tracked object type (interface, ip_sla, ...) set in an object, if any."""
    for key in TYPES:
        if obj.get(key):
            return key
    return None


class TrackObjects(ResourceModule):
    """
    The ios_track_objects config class
    """

    def __init__(self, module):
        super(TrackObjects, self).__init__(
            empty_fact_val=[],
            facts_module=Facts(module),
            module=module,
            resource="track_objects",
            tmplt=TrackObjectsTemplate(),
        )

    def execute_module(self):
        """Execute the module

        :rtype: A dictionary
        :returns: The result from module execution
        """
        if self.state not in ["parsed", "gathered"]:
            self.generate_commands()
            self.run_commands()
        return self.result

    def generate_commands(self):
        """Generate configuration commands to send based on
        want, have and desired state.
        """
        self._validate(self.want or [])
        wantd = self._by_id(self.want)
        haved = self._by_id(self.have)

        if self.state == "deleted":
            self._deleted(wantd, haved)
            return

        if self.state == "overridden":
            for obj_id in haved:
                if obj_id not in wantd:
                    self._remove(obj_id)

        # Keep task ordering so emitted commands are deterministic.
        for obj_id, want in wantd.items():
            self._compare_object(want, haved.get(obj_id, {}))

    def _deleted(self, wantd, haved):
        if wantd:
            unsupported = getattr(self._module, "_ios_track_objects_unsupported_ids", set())
            targets = [obj_id for obj_id in wantd if obj_id in haved or obj_id in unsupported]
        else:
            targets = list(haved)
        for obj_id in targets:
            self._remove(obj_id)

    def _validate(self, objects):
        """Refuse a task that cannot be sent as it is written.

        Every value ends up in the command stream, a line break in one of them would start a
        new command, and an object_id that is listed twice would silently drop the first entry.
        """
        ids = [obj["object_id"] for obj in objects]
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        if duplicates:
            self._module.fail_json(
                msg="object_id must be unique, it is listed more than once: %s."
                % ", ".join(str(i) for i in duplicates),
            )
        for obj in objects:
            members = [o["object_id"] for o in (obj.get("boolean_list") or {}).get("objects") or []]
            duplicates = sorted({i for i in members if members.count(i) > 1})
            if duplicates:
                self._module.fail_json(
                    msg="track %s: boolean_list.objects must be unique, object_id is listed more than once: %s."
                    % (obj["object_id"], ", ".join(str(i) for i in duplicates)),
                )
            path = self._find_line_break(obj)
            if path:
                self._module.fail_json(
                    msg="track %s: %s must be a single line, it contains a line break."
                    % (obj["object_id"], path),
                )

    def _find_line_break(self, value, path=""):
        """Return the dotted option path of the first string containing a line break, or None."""
        if isinstance(value, str):
            return path if "\n" in value or "\r" in value else None
        if isinstance(value, dict):
            return self._find_line_break_in_dict(value, path)
        if isinstance(value, list):
            for item in value:
                found = self._find_line_break(item, path)
                if found:
                    return found
        return None

    def _find_line_break_in_dict(self, mapping, path):
        for key, item in mapping.items():
            sub = "%s.%s" % (path, key) if path else key
            found = self._find_line_break(item, sub)
            if found:
                return found
        return None

    @staticmethod
    def _by_id(objects):
        result = {}
        for obj in deepcopy(objects) or []:
            # "Gi1" in the task and "GigabitEthernet1" on the device are the same interface
            if obj.get("interface"):
                obj["interface"]["name"] = normalize_interface(obj["interface"]["name"])
            result[obj["object_id"]] = obj
        return result

    def _remove(self, obj_id):
        self.commands.append(self._tmplt.render({"object_id": obj_id}, "object_id", True))

    def _header(self, obj):
        kind = _type(obj)
        return self._tmplt.render(obj, kind, False)

    def _compare_object(self, want, have):
        want, want_type = self._resolve_type(want, have)

        begin = len(self.commands)
        if have and _type(have) != want_type:
            want, have = self._recreate_object(want, have, want_type)
            begin = len(self.commands)

        if self.state == "merged" and have:
            want = self._merge(want, have)

        # Changes within the same tracked type are applied in place without deleting the object.
        header_changed = not have or self._header(have) != self._header(want)

        self._compare_route_vrf(want, have)
        self._compare_objects(want, have)
        self._compare_delay(want, have)

        if header_changed:
            self.commands.insert(begin, self._header(want))
        elif len(self.commands) != begin:
            self.commands.insert(begin, self._tmplt.render(want, "object_id", False))

    def _resolve_type(self, want, have):
        obj_id = want["object_id"]
        want_type = _type(want)
        if self.state == "merged" and not want_type and have:
            # Keep the existing tracked type when the task only updates attributes like delay.
            want = {**have, **{k: v for k, v in want.items() if v}}
            want_type = _type(want)
        if not want_type:
            reason = (
                "object does not exist on the device" if not have else "with state %s" % self.state
            )
            self._module.fail_json(
                msg="Tracked object %s requires a type (interface, ip_sla, ip_route, or boolean_list): %s."
                % (obj_id, reason),
            )
        return want, want_type

    def _recreate_object(self, want, have, want_type):
        """Delete an existing tracked object before recreating it with a different type."""
        obj_id = want["object_id"]
        if self.state == "merged":
            self.warnings.append(
                "Tracked object %s changed type from %s to %s under state merged; "
                "IOS requires deleting and recreating the object (no track %s)."
                % (obj_id, _type(have), want_type, obj_id),
            )
            if have.get("delay"):
                want = {**want, "delay": {**have["delay"], **(want.get("delay") or {})}}
        self._remove(obj_id)
        return want, {}

    @staticmethod
    def _merge(want, have):
        merged = dict_merge(have, {k: v for k, v in want.items() if k != "boolean_list"})
        if want.get("boolean_list"):
            members = {
                o["object_id"]: o for o in (have.get("boolean_list") or {}).get("objects", [])
            }
            members.update({o["object_id"]: o for o in want["boolean_list"].get("objects", [])})
            merged["boolean_list"] = {
                "operator": want["boolean_list"]["operator"],
                "objects": list(members.values()),
            }
        return merged

    def _compare_route_vrf(self, want, have):
        if want.get("ip_route") or have.get("ip_route"):
            want_vrf = (want.get("ip_route") or {}).get("vrf")
            have_vrf = (have.get("ip_route") or {}).get("vrf")
            if want_vrf != have_vrf:
                if have_vrf:
                    self.addcmd(have, "vrf", True)
                if want_vrf:
                    self.addcmd(want, "vrf", False)

    def _compare_delay(self, want, have):
        want_delay = want.get("delay") or {}
        have_delay = have.get("delay") or {}
        if self.state == "merged":
            want_delay = {**have_delay, **want_delay}
        if want_delay == have_delay:
            return
        if have_delay and any(k not in want_delay for k in have_delay):
            # "delay up 30" does not clear a configured "down", so start from scratch
            self.commands.append(self._tmplt.render(have, "delay", True))
        if want_delay:
            self.commands.append(self._tmplt.render({"delay": want_delay}, "delay", False))

    def _compare_objects(self, want, have):
        want_list = want.get("boolean_list")
        if not want_list:
            return
        want_members = {o["object_id"]: bool(o.get("negate")) for o in want_list.get("objects", [])}
        have_members = {
            o["object_id"]: bool(o.get("negate"))
            for o in (have.get("boolean_list") or {}).get("objects", [])
        }
        for member in have_members:
            # a member that stays in the list is changed by adding it again, "object N" replaces "object N not"
            if member not in want_members and self.state != "merged":
                self.commands.append(
                    self._tmplt.render({"member": member}, "boolean_object", True),
                )
        for member, negate in want_members.items():
            if have_members.get(member) != negate or member not in have_members:
                self.commands.append(
                    self._tmplt.render(
                        {"member": member, "negate": negate},
                        "boolean_object",
                        False,
                    ),
                )

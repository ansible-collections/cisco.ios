#
# -*- coding: utf-8 -*-
# Copyright 2022 Red Hat
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
#

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The ios_l2_interfaces config file.
It is in this file where the current configuration (as dict)
is compared to the provided configuration (as dict) and the command set
necessary to bring the current configuration to its desired end-state is
created.
"""

from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.rm_base.resource_module import (
    ResourceModule,
)
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.utils import (
    dict_merge,
)

from ansible_collections.cisco.ios.plugins.module_utils.network.ios.facts.facts import Facts
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.rm_templates.l2_interfaces import (
    L2_interfacesTemplate,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.utils.utils import (
    generate_switchport_trunk,
    normalize_interface,
    vlan_list_to_range,
    vlan_range_to_list,
)


class L2_interfaces(ResourceModule):
    """
    The ios_l2_interfaces config class
    """

    def __init__(self, module):
        super(L2_interfaces, self).__init__(
            empty_fact_val={},
            facts_module=Facts(module),
            module=module,
            resource="l2_interfaces",
            tmplt=L2_interfacesTemplate(),
        )
        self.parsers = [
            "access.vlan",
            "access.vlan_name",
            "voice.vlan",
            "voice.vlan_tag",
            "voice.vlan_name",
            "trunk.encapsulation",
            "mode",
            "trunk.native_vlan",
            "private_vlan",
            "app_interface",
            "nonegotiate",
            "vepa",
            "host",
            "protected",
            "block_options.multicast",
            "block_options.unicast",
            "spanning_tree.bpdufilter",
            "spanning_tree.bpduguard",
            "spanning_tree.cost",
            "spanning_tree.guard",
            "spanning_tree.link_type",
            "spanning_tree.mst",
            "spanning_tree.port_priority",
            "spanning_tree.portfast",
            "spanning_tree.rootguard",
            "spanning_tree.vlan",
            "xconnect",
            "encapsulation",
        ]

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
        wantd = {entry["name"]: entry for entry in self.want}
        haved = {entry["name"]: entry for entry in self.have}

        for each in wantd, haved:
            self.process_list_attrs(each)

        # Normalize want's spanning-tree sub-dicts (bpdufilter, bpduguard, portfast) so that
        # canonical comparison with parsed facts is idempotent across false/redundant keys.
        self._normalize_spanning_tree(wantd, haved)

        # if state is merged, merge want onto have and then compare
        if self.state == "merged":
            raw_wantd = {
                k: dict(v["spanning_tree"]) for k, v in wantd.items() if v.get("spanning_tree")
            }
            wantd = dict_merge(haved, wantd)
            self._replace_atomic_spanning_tree(wantd, raw_wantd)
        else:
            self._strip_cleared_spanning_tree(wantd)

        # if state is deleted, empty out wantd and set haved to wantd
        if self.state == "deleted":
            haved = {k: v for k, v in haved.items() if k in wantd or not wantd}
            wantd = {}

        # remove superfluous config for overridden and deleted
        if self.state in ["overridden", "deleted"]:
            for k, have in haved.items():
                if k not in wantd:
                    self._compare(want={}, have=have)

        for k, want in wantd.items():
            self._compare(want=want, have=haved.pop(k, {}))

    def _compare(self, want, have):
        """Leverages the base class `compare()` method and
        populates the list of commands to be run by comparing
        the `want` and `have` data with the `parsers` defined
        for the L2_interfaces network resource.
        """
        begin = len(self.commands)
        parsers = list(self.parsers)
        have_mode = have.get("mode", "")
        want_mode = want.get("mode", "")
        have_trunk_encap = have.get("trunk", {}).get("encapsulation")
        want_trunk_encap = want.get("trunk", {}).get("encapsulation")

        have_xconnect = have.get("xconnect")
        want_xconnect = want.get("xconnect")

        have_encap = have.get("encapsulation")
        want_encap = want.get("encapsulation")

        reverse_order = False
        if self.state in ["deleted", "purged"]:
            reverse_order = True

        elif self.state in ["replaced", "overridden"]:
            if have_mode == "trunk" and (
                want_mode != "trunk" or have_trunk_encap != want_trunk_encap
            ):
                reverse_order = True

        REORDER_KEYS = [
            "trunk.encapsulation",
            "encapsulation",
            "xconnect",
        ]

        if reverse_order:
            for key in REORDER_KEYS:
                if key in parsers:
                    parsers.remove(key)
                    parsers.insert(parsers.index("mode") + 1, key)
        if self.state in ["replaced", "overridden", "deleted", "purged"]:
            if have_xconnect and want_xconnect and have_xconnect != want_xconnect:
                cmd = self._tmplt.render(have, "xconnect", False)
                self.commands.append("no " + cmd)
            if have_encap and want_encap and have_encap != want_encap:
                cmd = self._tmplt.render(have, "encapsulation", False)
                self.commands.append("no " + cmd)

        self.compare(parsers=parsers, want=want, have=have)
        self.compare_list(want, have)
        if len(self.commands) != begin:
            self.commands.insert(begin, self._tmplt.render(want or have, "name", False))

    def compare_list(self, want, have):
        for vlan in ["allowed_vlans", "pruning_vlans"]:
            cmd_always = list(
                set(want.get("trunk", {}).get(vlan, [])) - set(have.get("trunk", {}).get(vlan, [])),
            )  # find vlans to create wrt have
            if self.state != "merged":
                rem_vlan = []
                for vl_no in have.get("trunk", {}).get(vlan, []):
                    if vl_no not in cmd_always and vl_no not in want.get("trunk", {}).get(vlan, []):
                        rem_vlan.append(vl_no)
                if (
                    not want.get("trunk", {}).get(vlan, []) and rem_vlan
                ):  # remove vlan all as want blank
                    self.commands.append(
                        "no switchport trunk {0} vlan".format(vlan.split("_", maxsplit=1)[0]),
                    )
                elif rem_vlan:  # remove excess vlans for replaced overridden with vlan entries
                    self.commands.append(
                        "switchport trunk {0} vlan remove {1}".format(
                            vlan.split("_", maxsplit=1)[0],
                            vlan_list_to_range(sorted(rem_vlan)),
                        ),
                    )
            if self.state != "deleted" and cmd_always:  # add configuration needed
                self.commands.extend(
                    generate_switchport_trunk(
                        vlan.split("_", maxsplit=1)[0],
                        have.get("trunk", {}).get(vlan, []),
                        vlan_list_to_range(sorted(cmd_always)),
                    ),
                )

    def _normalize_spanning_tree(self, wantd, haved):
        """Canonicalize spanning_tree.bpdufilter, bpduguard, and portfast in wantd.

        Each of these renders a single mutually exclusive CLI command, and parsed facts only
        carry the active key (e.g. ``{"enabled": True}``, ``{"trunk": True}``,
        ``{"disabled": True}``, or ``{"trunk": False}`` for bare ``spanning-tree portfast``).
        Normalizing explicit ``False`` flags prevents spurious diffs and invalid bare commands.
        """
        for name, want in wantd.items():
            stp = want.get("spanning_tree")
            if not stp:
                continue
            have_stp = haved.get(name, {}).get("spanning_tree") or {}
            self._normalize_bpdu(stp, have_stp, "bpdufilter")
            self._normalize_bpdu(stp, have_stp, "bpduguard")
            self._normalize_portfast(stp, have_stp)

    def _normalize_bpdu(self, stp, have_stp, key):
        if key not in stp:
            return
        val = stp[key]
        if val.get("enabled"):
            stp[key] = {"enabled": True}
        elif val.get("disabled"):
            stp[key] = {"disabled": True}
        else:
            # Explicit False flag (e.g. {"enabled": False}): negate if that mode is active on
            # the device (or under replaced/overridden); under merged, leave the opposite mode alone.
            have_val = have_stp.get(key) or {}
            negated_active = any(
                val.get(k) is False and have_val.get(k) for k in ("enabled", "disabled")
            )
            if self.state == "merged" and have_val and not negated_active:
                stp[key] = dict(have_val)
            else:
                stp[key] = None

    def _normalize_portfast(self, stp, have_stp):
        if "portfast" not in stp:
            return
        val = stp["portfast"]
        if val.get("disabled"):
            stp["portfast"] = {"disabled": True}
        elif val.get("trunk"):
            stp["portfast"] = {"trunk": True}
        elif val.get("trunk") is False:
            # Explicit trunk: false means access-mode `spanning-tree portfast`.
            stp["portfast"] = {"trunk": False}
        elif val.get("disabled") is False:
            # Turning off `portfast disable` without specifying trunk:
            # under merged, preserve existing non-disabled portfast (e.g. trunk: true or bare portfast);
            # otherwise clear portfast (removing `portfast disable` if set, or no-op if absent).
            have_pf = have_stp.get("portfast") or {}
            if self.state == "merged" and have_pf and not have_pf.get("disabled"):
                stp["portfast"] = dict(have_pf)
            else:
                stp["portfast"] = None

    @staticmethod
    def _strip_cleared_spanning_tree(wantd):
        for val in wantd.values():
            stp = val.get("spanning_tree")
            if not stp:
                continue
            for key in ("bpdufilter", "bpduguard", "portfast"):
                if stp.get(key) is None and key in stp:
                    stp.pop(key)

    @staticmethod
    def _replace_atomic_spanning_tree(wantd, raw_wantd):
        """Replace mutually exclusive spanning-tree sub-dicts wholesale under merged.

        Each of bpdufilter, bpduguard, and portfast renders a single CLI command
        (e.g. ``spanning-tree portfast disable`` vs ``spanning-tree portfast trunk``),
        so dict_merge must not keep stale keys from have when the task specifies a new value.
        """
        for name, stp in raw_wantd.items():
            target = wantd.get(name, {}).get("spanning_tree")
            if not target:
                continue
            for key in ("bpdufilter", "bpduguard", "portfast"):
                if key in stp:
                    if stp[key] is None:
                        target.pop(key, None)
                    else:
                        target[key] = stp[key]

    def process_list_attrs(self, param):
        if param:
            for k, val in param.items():
                val["name"] = normalize_interface(val["name"])
                if val.get("trunk"):
                    for vlan in ["allowed_vlans", "pruning_vlans"]:
                        if val.get("trunk").get(vlan):
                            val["trunk"][vlan] = vlan_range_to_list(val.get("trunk").get(vlan))

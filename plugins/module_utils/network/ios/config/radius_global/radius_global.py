# -*- coding: utf-8 -*-
# Copyright 2026 Red Hat
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The ios_radius_global config file.
It is in this file where the current configuration (as dict)
is compared to the provided configuration (as dict) and the command set
necessary to bring the current configuration to its desired end-state is
created.
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from copy import deepcopy
from ipaddress import ip_address

from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.rm_base.resource_module import (
    ResourceModule,
)

from ansible_collections.cisco.ios.plugins.module_utils.network.ios.facts.facts import (
    Facts,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.rm_templates.radius_global import (
    RadiusGlobalTemplate,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.utils.utils import (
    normalize_interface,
)


# IOS does not print what is set to its default, a missing line is the default
SCALAR_DEFAULTS = {"timeout": 5, "retransmit": 3, "deadtime": 0}
DEAD_CRITERIA_DEFAULT = {"time": 10, "tries": 10}
PORT_DEFAULTS = {"auth_port": 1812, "acct_port": 1813}
ATTRIBUTE_OPTIONS = (
    "on_for_login_auth",
    "access_request_include",
    "include_in_access_req",
    "include_in_acct_req",
)
# attributes that IOS sends by default, "no radius-server attribute 77 ..." is printed when they are off
ON_BY_DEFAULT = {77: ("include_in_access_req", "include_in_acct_req")}
GLOBAL_KEYS = (
    "timeout",
    "retransmit",
    "deadtime",
    "dead_criteria",
    "load_balance",
    "source_interface",
)


class RadiusGlobal(ResourceModule):
    """
    The ios_radius_global config class
    """

    def __init__(self, module):
        super(RadiusGlobal, self).__init__(
            empty_fact_val={},
            facts_module=Facts(module),
            module=module,
            resource="radius_global",
            tmplt=RadiusGlobalTemplate(),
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
        self._validate(self.want)
        want = self._prepare(self.want)
        have = self._prepare(self.have)
        wservers, hservers = want.pop("servers"), have.pop("servers")
        wattrs, hattrs = want.pop("attributes"), have.pop("attributes")

        if self.state == "deleted":
            self._deleted(want, have, wservers, hservers, wattrs, hattrs)
            return

        self._globals(want, have)
        self._attributes(wattrs, hattrs)

        if self.state == "overridden":
            for name in hservers:
                if name not in wservers:
                    self.addcmd({"name": name}, "server", True)
        # keep the order of the task, it makes the commands deterministic
        for name, server in wservers.items():
            self._server(server, hservers.get(name, {}))

    def _validate(self, want):
        """Refuse a task that cannot be sent as it is written.

        Every value ends up in the command stream, a line break in one of them would start a
        new command, and an entry that is listed twice would silently drop the first one.
        Secret values are never part of the messages.
        """
        self._check_unique(want)
        self._check_line_breaks(want)

    def _check_unique(self, want):
        for option, key in (("servers", "name"), ("attributes", "number")):
            keys = [item[key] for item in (want or {}).get(option) or []]
            duplicates = sorted({k for k in keys if keys.count(k) > 1}, key=str)
            if duplicates:
                self._module.fail_json(
                    msg="%s of %s must be unique, it is listed more than once: %s."
                    % (key, option, ", ".join(str(k) for k in duplicates)),
                )

    def _check_line_breaks(self, want):
        for option, value in (want or {}).items():
            if isinstance(value, list):
                for index, item in enumerate(value):
                    path = self._find_line_break(item)
                    if path:
                        self._fail_line_break("%s entry %d" % (option, index + 1), path)
            else:
                path = self._find_line_break(value)
                if path:
                    self._fail_line_break("global options", "%s.%s" % (option, path))

    def _fail_line_break(self, entry, path):
        self._module.fail_json(
            msg="%s: %s must be a single line, it contains a line break." % (entry, path),
        )

    def _find_line_break(self, value, path=""):
        """Return the name of the first option holding a line break, or None."""
        if isinstance(value, str):
            return path or "value" if "\n" in value or "\r" in value else None
        if isinstance(value, dict):
            for key, item in value.items():
                found = self._find_line_break(item, "%s.%s" % (path, key) if path else key)
                if found:
                    return found
        return None

    def _prepare(self, config):
        """Servers and attributes as dicts, interface names in their full form."""
        config = deepcopy(config) or {}
        config["servers"] = {server["name"]: server for server in config.get("servers", [])}
        config["attributes"] = {attr["number"]: attr for attr in config.get("attributes", [])}
        source = config.get("source_interface")
        if source:
            source["name"] = normalize_interface(source["name"])
        for number, attr in config["attributes"].items():
            for option in ON_BY_DEFAULT.get(number, ()):
                if attr.get(option) is False:
                    self._module.fail_json(
                        msg="attribute %s is sent by default, %s cannot be switched off with this module."
                        % (number, option),
                    )
        return config

    # ------------------------------------------------------------------ global options
    def _globals(self, want, have):
        wanted = {key: want.get(key) for key in GLOBAL_KEYS}
        if self.state == "merged":
            # an option that is not in the task is not touched
            wanted = {
                key: (value if value is not None else have.get(key))
                for key, value in wanted.items()
            }
        for key in SCALAR_DEFAULTS:
            self._compare_scalar(key, wanted, have)
        self._compare_dead_criteria(wanted.get("dead_criteria"), have.get("dead_criteria"))
        self.compare(parsers=["load_balance", "source_interface"], want=wanted, have=have)

    def _compare_scalar(self, key, want, have):
        default = SCALAR_DEFAULTS[key]
        want_value, have_value = want.get(key), have.get(key)
        if want_value is None:
            # not wanted: back to the default
            if have_value is not None and have_value != default:
                self.addcmd(have, key, True)
        elif want_value != (have_value if have_value is not None else default):
            if want_value == default:
                # "radius-server deadtime 0" is invalid input, the bare "no" form is the way back to the default
                self.addcmd(have, key, True)
            else:
                self.addcmd(want, key, False)

    def _compare_dead_criteria(self, want, have):
        effective_have = dict(DEAD_CRITERIA_DEFAULT, **(have or {}))
        if want is None:
            if effective_have != DEAD_CRITERIA_DEFAULT:
                self.addcmd({"dead_criteria": effective_have}, "dead_criteria", True)
            return
        effective_want = dict(
            DEAD_CRITERIA_DEFAULT,
            **{k: v for k, v in want.items() if v is not None},
        )
        if self.state == "merged":
            effective_want = dict(
                effective_have,
                **{k: v for k, v in want.items() if v is not None},
            )
        if effective_want == effective_have:
            return
        if effective_want == DEAD_CRITERIA_DEFAULT:
            self.addcmd({"dead_criteria": effective_have}, "dead_criteria", True)
        else:
            self.addcmd({"dead_criteria": effective_want}, "dead_criteria", False)

    # ------------------------------------------------------------------ attributes
    def _attributes(self, wattrs, hattrs):
        numbers = list(wattrs)
        if self.state in ("replaced", "overridden"):
            numbers += [number for number in hattrs if number not in wattrs]
        for number in numbers:
            have = dict(hattrs.get(number, {}), number=number)
            want = dict(wattrs.get(number, {}), number=number)
            if self.state == "merged":
                # an option that is not in the task is not touched
                want = dict(
                    have,
                    **{key: value for key, value in want.items() if value is not None},
                )
            for option in ATTRIBUTE_OPTIONS:
                self.compare(parsers=["attribute_" + option], want=want, have=have)

    # ------------------------------------------------------------------ servers
    def _server(self, want, have):
        name = want["name"]
        begin = len(self.commands)
        want_address = want.get("address")
        if not have and not (
            want_address and (want_address.get("ipv4") or want_address.get("ipv6"))
        ):
            self._module.fail_json(
                msg="The address (ipv4 or ipv6) of the new radius server %s is required." % name,
            )

        self._compare_address(want_address, have.get("address"))
        self._compare_key(want.get("key"), have.get("key"))

        wanted = dict(want, name=name)
        if self.state == "merged":
            wanted = {
                key: (want.get(key) if want.get(key) is not None else have.get(key))
                for key in ("timeout", "retransmit")
            }
            wanted["name"] = name
        self.compare(parsers=["server_timeout", "server_retransmit"], want=wanted, have=have)

        if len(self.commands) != begin or not have:
            self.commands.insert(begin, self._tmplt.render({"name": name}, "server", False))

    def _compare_address(self, want, have):
        if not want:
            return
        have = have or {}
        want = dict(want)
        if self.state == "merged" and have:
            want = self._merge_address(want, have)
        if self._effective_address(want) != self._effective_address(have):
            self.addcmd({"address": want}, "server_address", False)

    @staticmethod
    def _merge_address(want, have):
        # Preserve unspecified ports from have; an address family in want replaces the other family.
        families = [family for family in ("ipv4", "ipv6") if want.get(family)]
        if families:
            family = families[0]
        else:
            family = "ipv4" if have.get("ipv4") else "ipv6"
        merged = {key: value for key, value in have.items() if key in PORT_DEFAULTS}
        merged[family] = want.get(family) or have.get(family)
        merged.update(
            {
                key: value
                for key, value in want.items()
                if key in PORT_DEFAULTS and value is not None
            },
        )
        return merged

    def _effective_address(self, address):
        address = address or {}
        return {
            "ipv4": self._host(address.get("ipv4")),
            "ipv6": self._host(address.get("ipv6")),
            "auth_port": address.get("auth_port", PORT_DEFAULTS["auth_port"]),
            "acct_port": address.get("acct_port", PORT_DEFAULTS["acct_port"]),
        }

    @staticmethod
    def _host(host):
        """An IP address as an address, IOS prints 2001:DB8::10 for 2001:db8::10, a host name in lower case."""
        if not host:
            return host
        try:
            return ip_address(host).compressed
        except ValueError:
            return host.lower()

    def _compare_key(self, want, have):
        """IOS prints the key encrypted: a clear text key cannot be compared, it is only sent when there is none."""
        if want:
            if have is None:
                self.addcmd({"key": want}, "server_key", False)
            elif want.get("type", 0) != 0 and (want["type"], want["value"]) != (
                have["type"],
                have["value"],
            ):
                self.addcmd({"key": want}, "server_key", False)
        elif have is not None and self.state in ("replaced", "overridden"):
            self.addcmd({"key": have}, "server_key", True)

    # ------------------------------------------------------------------ deleted
    def _deleted(self, want, have, wservers, hservers, wattrs, hattrs):
        everything = not (
            wservers or wattrs or any(want.get(key) is not None for key in GLOBAL_KEYS)
        )
        self._delete_servers(everything, wservers, hservers)
        if everything:
            reset_keys = GLOBAL_KEYS
        else:
            reset_keys = [key for key in GLOBAL_KEYS if want.get(key) is not None]
        self._reset_globals(reset_keys, have)
        self._delete_attributes(hattrs if everything else wattrs, hattrs)

    def _delete_servers(self, everything, wservers, hservers):
        for name in hservers if everything else wservers:
            if name in hservers:
                self.addcmd({"name": name}, "server", True)

    def _reset_globals(self, reset_keys, have):
        named = {key: None for key in GLOBAL_KEYS}
        for key in SCALAR_DEFAULTS:
            if key in reset_keys:
                self._compare_scalar(key, named, have)
        if "dead_criteria" in reset_keys:
            self._compare_dead_criteria(None, have.get("dead_criteria"))
        for key in ("load_balance", "source_interface"):
            if key in reset_keys and have.get(key):
                self.addcmd(have, key, True)

    def _delete_attributes(self, numbers, hattrs):
        for number in numbers:
            if number in hattrs:
                for option in ATTRIBUTE_OPTIONS:
                    if hattrs[number].get(option):
                        self.addcmd(
                            dict(hattrs[number], number=number),
                            "attribute_" + option,
                            True,
                        )

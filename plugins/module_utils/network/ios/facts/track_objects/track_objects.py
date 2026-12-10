# -*- coding: utf-8 -*-
# Copyright 2026 Red Hat
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The ios track fact class
It is in this file the configuration is collected from the device
for a given resource, parsed, and the facts tree is populated
based on the configuration.
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

from ipaddress import ip_network

from ansible_collections.ansible.netcommon.plugins.module_utils.network.common import (
    utils,
)

from ansible_collections.cisco.ios.plugins.module_utils.network.ios.argspec.track_objects.track_objects import (
    TrackObjectsArgs,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.rm_templates.track_objects import (
    TrackObjectsTemplate,
)


class TrackObjectsFacts(object):
    """The ios_track_objects facts class."""

    def __init__(self, module):
        self._module = module
        self.argument_spec = TrackObjectsArgs.argument_spec

    def get_track_objects_data(self, connection):
        return connection.get("show running-config | section ^track")

    def populate_facts(self, connection, ansible_facts, data=None):
        """Populate the facts for TrackObjects network resource.

        :param connection: the device connection
        :param ansible_facts: Facts dictionary
        :param data: previously collected conf

        :rtype: dictionary
        :returns: facts
        """
        facts = {}

        if not data:
            data = self.get_track_objects_data(connection)

        track_parser = TrackObjectsTemplate(lines=(data or "").splitlines(), module=self._module)
        parsed = track_parser.parse()

        unsupported_ids = sorted(int(k) for k, v in parsed.items() if v.get("unsupported"))
        unsupported_set = set(unsupported_ids)
        # Record unmanaged object IDs on the module so config can honour explicit `deleted`
        # and only emit the ignore warning once even when facts run for both before and after.
        if not hasattr(self._module, "_ios_track_objects_unsupported_ids"):
            self._module._ios_track_objects_unsupported_ids = unsupported_set
            if unsupported_ids:
                self._module.warn(
                    "Tracked object(s) %s use a type not managed by ios_track_objects and are ignored."
                    % ", ".join(str(k) for k in unsupported_ids),
                )
        objs = [
            self._clean(parsed[k]) for k in sorted(parsed, key=int) if int(k) not in unsupported_set
        ]

        ansible_facts["ansible_network_resources"].pop("track_objects", None)

        params = utils.remove_empties(
            track_parser.validate_config(self.argument_spec, {"config": objs}, redact=True),
        )

        facts["track_objects"] = params.get("config", [])
        ansible_facts["ansible_network_resources"].update(facts)

        return ansible_facts

    @staticmethod
    def _clean(obj):
        """Convert an IP route tracked object's address/mask pair into CIDR notation."""
        route = obj.get("ip_route")
        if route:
            mask = route.pop("mask", None)
            if mask:
                route["prefix"] = str(
                    ip_network("{0}/{1}".format(route["prefix"], mask), strict=False),
                )
        return obj

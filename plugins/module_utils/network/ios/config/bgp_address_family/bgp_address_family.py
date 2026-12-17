#
# -*- coding: utf-8 -*-
# Copyright 2020 Red Hat
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
#

from __future__ import absolute_import, division, print_function


__metaclass__ = type

"""
The cisco.ios_bgp_address_family config file.
It is in this file where the current configuration (as dict)
is compared to the provided configuration (as dict) and the command set
necessary to bring the current configuration to its desired end-state is
created.
"""

import re

from copy import deepcopy

from ansible.module_utils.connection import ConnectionError
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.rm_base.resource_module import (
    ResourceModule,
)
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.utils import (
    dict_merge,
)

from ansible_collections.cisco.ios.plugins.module_utils.network.ios.facts.facts import Facts
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.rm_templates.bgp_address_family import (
    Bgp_address_familyTemplate,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.utils.utils import (
    merge_bmp_activate,
    normalize_bmp_activate,
    validate_neighbor_addresses,
)


class Bgp_address_family(ResourceModule):
    """
    The cisco.ios_bgp_address_family config class
    """

    parsers = [
        "advertise",
        "as_number",  # generic
        "aggregate_addresses",
        "auto_summary",
        "default",
        "default_information",
        "default_metric",
        "distance",
        "maximum_paths.paths",
        "maximum_paths.eibgp",
        "maximum_paths.ibgp",
        "maximum_secondary_paths.paths",
        "maximum_secondary_paths.eibgp",
        "maximum_secondary_paths.ibgp",
        "table_map",
        "bgp.additional_paths.select",  # bgp
        "bgp.additional_paths.install",
        "bgp.additional_paths.receive",
        "bgp.additional_paths.send",
        "bgp.aggregate_timer",
        "bgp.dmzlink_bw",
        "bgp.nexthop.route_map",
        "bgp.nexthop.trigger.delay",
        "bgp.nexthop.trigger.enable",
        "bgp.redistribute_internal",
        "bgp.route_map",
        "bgp.scan_time",
        "bgp.soft_reconfig_backup",
        "bgp.update_group",
        "bgp.dampening",
        "bgp.slow_peer_options.detection.enable",
        "bgp.slow_peer_options.detection.threshold",
        "bgp.slow_peer_options.split_update_group.dynamic",
        "bgp.slow_peer.split_update_group.permanent",
        "snmp.context.user",  # snmp
        "snmp.context.community",
        "redistribute.application",  # redistribute
        "redistribute.bgp",
        "redistribute.connected",
        "redistribute.eigrp",
        "redistribute.isis",
        "redistribute.iso_igrp",
        "redistribute.lisp",
        "redistribute.mobile",
        "redistribute.odr",
        "redistribute.ospf",
        "redistribute.ospfv3",
        "redistribute.rip",
        "redistribute.static",
        "redistribute.vrf",  # redistribute
    ]

    def __init__(self, module):
        super(Bgp_address_family, self).__init__(
            empty_fact_val={},
            facts_module=Facts(module),
            module=module,
            resource="bgp_address_family",
            tmplt=Bgp_address_familyTemplate(),
        )

    _TOPOLOGY_INIT_RE = re.compile(r"Error initializing topology", re.I)

    def execute_module(self):
        """Execute the module

        :rtype: A dictionary
        :returns: The result from module execution
        """
        if self.state not in ["parsed", "gathered"]:
            self.generate_commands()
            self.run_commands()
        return self.result

    def run_commands(self):
        """Send commands to the device, with a human-friendly error
        when an address-family requires a platform license that is
        not active (e.g. l2vpn vpls needs DNA-Advantage)."""
        try:
            super().run_commands()
        except ConnectionError as exc:
            if self._TOPOLOGY_INIT_RE.search(str(exc)):
                self._module.fail_json(
                    msg=(
                        "The device rejected an address-family with "
                        "'%% BGP: Error initializing topology'. "
                        "This typically means the required platform license "
                        "is not active (e.g. 'license boot level ax' on "
                        "CSR1000v, or 'license boot level network-advantage "
                        "addon dna-advantage' on Catalyst 8000v/9000). "
                        "Enable the appropriate license and reload the device."
                    ),
                    commands=self.commands,
                )
            raise

    def generate_commands(self):
        """Generate configuration commands to send based on
        want, have and desired state.
        """
        if self.state in ["merged", "replaced", "overridden"]:
            if self.have.get("as_number") and self.want.get("as_number") != self.have.get(
                "as_number",
            ):
                self._module.fail_json(
                    msg="BGP is already running. Only one BGP instance is allowed per device.",
                )

        for each in self.want, self.have:
            each["address_family"] = self._bgp_add_fam_list_to_dict(each.get("address_family", []))

        if self.state in ["merged", "replaced", "overridden", "rendered", "deleted"]:
            validate_neighbor_addresses(self._module, self.want)

        wantd = self.want
        haved = self.have

        # "neighbor X remote-as Y" is global BGP (1-space indent), not AF-level (2-space).
        # _bgp_add_fam_list_to_dict keys AFs as afi+"_"+safi+"_"+vrf; all empty → "__".
        # Pop it to avoid treating it as a real AF; pass neighbors to _compare for idempotency.
        global_neighbors = haved.get("address_family", {}).pop("__", {}).get("neighbors", {})

        if self.state == "merged":
            bmp_activate = {}
            for af_key, want_af in wantd.get("address_family", {}).items():
                have_nbrs = haved.get("address_family", {}).get(af_key, {}).get("neighbors", {})
                for addr, nbr in want_af.get("neighbors", {}).items():
                    if nbr.get("bmp_activate"):
                        bmp_activate[(af_key, addr)] = merge_bmp_activate(
                            have_nbrs.get(addr, {}).get("bmp_activate"),
                            nbr["bmp_activate"],
                        )
            wantd = dict_merge(haved, wantd)
            for (af_key, addr), value in bmp_activate.items():
                wantd["address_family"][af_key]["neighbors"][addr]["bmp_activate"] = value

        if self.state in ["overridden", "replaced"]:
            all_neighbors_to_delete = set()

            for af_key, have_af_val in haved.get("address_family", {}).items():
                want_af_val = wantd.get("address_family", {}).get(af_key)

                if self.state == "overridden" and want_af_val is None:
                    all_neighbors_to_delete.update(have_af_val.get("neighbors", {}).keys())
                    continue

                if want_af_val and "neighbors" in want_af_val:
                    have_neighbors = set(have_af_val.get("neighbors", {}).keys())
                    want_neighbors = set(want_af_val.get("neighbors", {}).keys())
                    neighbors_to_remove_from_af = have_neighbors - want_neighbors
                    all_neighbors_to_delete.update(neighbors_to_remove_from_af)

            for neighbor_addr in all_neighbors_to_delete:
                self.addcmd({"neighbor_address": neighbor_addr}, "neighbor_address", True)

        if self.state == "deleted":
            for k, have in haved.get("address_family", {}).items():
                if wantd.get("address_family"):
                    if wantd["address_family"].get(k):
                        self.commands.append(
                            self._tmplt.render(wantd["address_family"].get(k, {}), "afi", True),
                        )
                else:  # to clear off all afs
                    # IOS auto-creates an empty address-family ipv4 unicast when
                    # global neighbor statements exist; it re-appears on every
                    # config read and cannot be durably removed while those
                    # statements remain, so skip it to keep delete-all idempotent.
                    if global_neighbors and not (set(have.keys()) - {"afi", "safi", "vrf"}):
                        continue
                    self.commands.append(self._tmplt.render(have, "afi", True))

        # remove superfluous config
        if self.state in ["overridden"]:
            for k, have in haved.get("address_family").items():
                if k not in wantd.get("address_family", {}):
                    self._compare(want={}, have=have, global_neighbors=global_neighbors)

        if self.state != "deleted":  # not deleted state
            for k, want in wantd.get("address_family", {}).items():
                self._compare(
                    want=want,
                    have=haved["address_family"].pop(k, {}),
                    global_neighbors=global_neighbors,
                )

        # adds router bgp AS_NUMB command
        if len(self.commands) > 0:
            if self.want.get("as_number"):
                as_number = self.want
            else:
                as_number = self.have
            self.commands.insert(0, self._tmplt.render(as_number, "as_number", False))

    def _compare(self, want, have, global_neighbors=None):
        begin = len(self.commands)
        # for everything else
        self.compare(parsers=self.parsers, want=want, have=have)
        # for neighbors
        self._compare_neighbor_lists(
            want.get("neighbors", {}),
            have.get("neighbors", {}),
            global_neighbors=global_neighbors,
        )
        # for networks
        self._compare_network_lists(want.get("networks", {}), have.get("networks", {}))
        # for aggregate_addresses
        self._compare_agg_add_lists(
            want.get("aggregate_addresses", {}),
            have.get("aggregate_addresses", {}),
        )
        # for distribution of ospfv2 and ospfv3 routes
        for ospf_version in ["ospf", "ospfv3"]:
            self._compare_redist_ospf(
                ospf_version,
                want.get("redistribute", {}).get(ospf_version, {}),
                have.get("redistribute", {}).get(ospf_version, {}),
            )
        # add af command
        if len(self.commands) != begin:
            self.commands.insert(begin, self._tmplt.render(want or have, "afi", False))
            self.commands.append("exit-address-family")

    def _compare_redist_ospf(self, _parser, w_attr, h_attr):
        """
        Adds and/or removes commands related to
        ospf and ospv3 redistribution
        :param _parser: ospf or ospfv3
        :param w_attr: content of want['redistribute']['ospf']
        :param h_attr:content of have['redistribute']['ospf']
        :return: None
        """
        for wkey, wentry in w_attr.items():
            if wentry != h_attr.pop(wkey, {}):
                # always negate the command in the
                # appropriate states before applying
                if self.state in ["overridden", "replaced"]:
                    self.addcmd(wentry, f"redistribute.{_parser}", True)
                self.addcmd(wentry, f"redistribute.{_parser}", False)

        # remove remaining items in have for replaced state
        for hkey, hentry in h_attr.items():
            self.addcmd(hentry, f"redistribute.{_parser}", True)

    def _get_nbr_remote_as(self, global_neighbors, name, w_neighbor, have_nbr):
        """Inject remote_as from global BGP neighbors into have_nbr for idempotency.
        On IOS, neighbor remote-as lives at the global BGP level, not inside an AF.
        Pull it into the AF-level have dict so compare() sees the correct existing value.
        """
        if not global_neighbors:
            return
        if not w_neighbor.get("remote_as"):
            return
        if have_nbr.get("remote_as"):
            return
        remote_as = global_neighbors.get(name, {}).get("remote_as")
        if remote_as:
            have_nbr["remote_as"] = remote_as

    def _get_nbr_inherit_peer_session(self, global_neighbors, name, w_neighbor, have_nbr):
        """Inject inherit_peer_session from global BGP neighbors into have_nbr for idempotency.
        A peer-session template commonly supplies remote-as itself, so IOS stores
        "neighbor X inherit peer-session Y" at the global BGP level (one-space indent)
        rather than inside an AF, same as remote-as. Pull it into the AF-level have
        dict so compare() sees the correct existing value.
        """
        if not global_neighbors:
            return
        if not w_neighbor.get("inherit_peer_session"):
            return
        if have_nbr.get("inherit_peer_session"):
            return
        inherit_peer_session = global_neighbors.get(name, {}).get("inherit_peer_session")
        if inherit_peer_session:
            have_nbr["inherit_peer_session"] = inherit_peer_session

    def _compare_neighbor_lists(self, want, have, global_neighbors=None):
        """Compare neighbor list of dict"""
        neig_parses = [
            "peer_group",
            "peer_group_name",
            "local_as",
            "remote_as",
            # A peer-session template can itself supply remote-as, so it must be
            # inherited before activate/inherit (peer-policy) — otherwise IOS-XE
            # silently drops commands issued for a neighbor whose identity
            # (remote-as) is not yet established.
            "inherit_peer_session",
            "activate",
            "additional_paths",
            "advertises.additional_paths",
            "advertises.best_external",
            "advertises.diverse_path",
            "advertise_map",
            "advertisement_interval",
            "aigp",
            "aigp.send.cost_community",
            "aigp.send.med",
            "allow_policy",
            "allowas_in",
            "as_override",
            "capability",
            "cluster_id",
            "default_originate",
            "default_originate.route_map",
            "description",
            "disable_connected_check",
            "ebgp_multihop",
            "distribute_list",
            "dmzlink_bw",
            "filter_list",
            "fall_over.bfd",
            "fall_over.route_map",
            "ha_mode",
            "inherit",
            "internal_vpn_client",
            "log_neighbor_changes",
            "maximum_prefix",
            "nexthop_self.set",
            "nexthop_self.all",
            "next_hop_unchanged.set",
            "next_hop_unchanged.allpaths",
            "password_options",
            "path_attribute.discard",
            "path_attribute.treat_as_withdraw",
            "route_maps",
            "remove_private_as.set",
            "remove_private_as.all",
            "remove_private_as.replace_as",
            "route_reflector_client",
            "route_server_client",
            "send_community.set",
            "send_community.both",
            "send_community.extended",
            "send_community.standard",
            "shutdown",
            "slow_peer_options.detection",
            "slow_peer_options.split_update_group",
            "soft_reconfiguration",
            "soo",
            "timers",
            "transport.connection_mode",
            "transport.multi_session",
            "transport.path_mtu_discovery",
            "ttl_security",
            "unsuppress_map",
            "version",
            "weight",
        ]

        for name, w_neighbor in want.items():
            have_nbr = have.pop(name, {})
            self._get_nbr_remote_as(global_neighbors, name, w_neighbor, have_nbr)
            self._get_nbr_inherit_peer_session(global_neighbors, name, w_neighbor, have_nbr)
            # bmp-activate is ignored by IOS-XE for a neighbor that does not exist yet,
            # so it must follow remote-as and activate
            want_bmp = w_neighbor.pop("bmp_activate", None)
            have_bmp = have_nbr.pop("bmp_activate", None)
            self.compare(parsers=neig_parses, want=w_neighbor, have=have_nbr)
            self._compare_bmp_activate(w_neighbor, have_nbr, want_bmp, have_bmp)
            for i in ["route_maps", "prefix_lists"]:  # handles route_maps, prefix_lists
                want_route_or_prefix = w_neighbor.pop(i, {})
                have_route_or_prefix = have_nbr.pop(i, {})
                for k_rmps, w_rmps in want_route_or_prefix.items():
                    have_rmps = have_route_or_prefix.pop(k_rmps, {})
                    w_rmps["neighbor_address"] = w_neighbor.get("neighbor_address")
                    if have_rmps:
                        have_rmps["neighbor_address"] = have_nbr.get("neighbor_address")
                        have_rmps = {i: have_rmps}
                    self.compare(parsers=[i], want={i: w_rmps}, have=have_rmps)
                self._negate_dropped(i, want_route_or_prefix, have_route_or_prefix, have_nbr)

    def _negate_dropped(self, parser, want_entries, have_entries, have_nbr):
        """Negate the route-maps or prefix-lists that are in have and absent from want.

        A neighbor holds one route-map or prefix-list per direction, so one that a want entry replaces is
        not negated: "no neighbor X route-map OLD in" would remove the NEW one that was just set.
        """
        wanted_directions = self._directions(want_entries)
        for key, h_entry in have_entries.items():
            if self._directions({key: h_entry}) & wanted_directions:
                continue
            h_entry["neighbor_address"] = have_nbr.get("neighbor_address")
            self.compare(parsers=[parser], want={}, have={parser: h_entry})

    @staticmethod
    def _directions(entries):
        """The directions (in, out) that the route-map or prefix-list entries are applied to."""
        return {
            direction
            for entry in entries.values()
            for direction in ("in", "out")
            if entry.get(direction)
        }

    def _compare_bmp_activate(self, w_neighbor, h_neighbor, w_bmp, h_bmp):
        """Compare neighbor bmp-activate.

        IOS-XE silently ignores a ``bmp-activate`` command on a neighbor that
        is already activated, so a change has to clear the old activation first.
        """
        want = normalize_bmp_activate(w_bmp)
        have = normalize_bmp_activate(h_bmp)
        if want == have:
            return
        address = w_neighbor.get("neighbor_address") or h_neighbor.get("neighbor_address")
        if have:
            self.commands.append("no neighbor {0} bmp-activate".format(address))
        if want:
            self.addcmd({"neighbor_address": address, "bmp_activate": want}, "bmp_activate", False)

    def _compare_network_lists(self, w_attr, h_attr):
        """Handling of network list options."""
        for wkey, wentry in w_attr.items():
            if wentry != h_attr.pop(wkey, {}):
                self.addcmd(wentry, "networks", False)

        # remove remaining items in have for replaced state
        for hkey, hentry in h_attr.items():
            self.addcmd(hentry, "networks", True)

    def _compare_agg_add_lists(self, w_attr, h_attr):
        """Handling of agg_add list options."""
        for wkey, wentry in w_attr.items():
            if wentry != h_attr.pop(wkey, {}):
                self.addcmd(wentry, "aggregate_addresses", False)
        # remove remaining items in have for replaced state
        for hkey, hentry in h_attr.items():
            self.addcmd(hentry, "aggregate_addresses", True)

    def _bgp_add_fam_list_to_dict(self, tmp_data):
        """Convert all list of dicts to dicts of dicts, also deals with deprecated attributes"""
        p_key = {
            "aggregate_address": "address",
            "aggregate_addresses": "address",
            "neighbor": "neighbor_address",
            "neighbors": "neighbor_address",
            "route_maps": "name",
            "prefix_lists": "name",
            "networks": "address",
            "network": "address",
            "ospf": "process_id",
            "ospfv3": "process_id",
        }

        af_data = {}
        for af in tmp_data:
            if af.get("afi") in ["ipv4", "ipv6"] and not af.get("safi"):
                af["safi"] = "unicast"
            _af = {}
            for k, tval in af.items():
                val = deepcopy(tval)
                if k == "neighbor" or k == "neighbors":
                    tmp = {}
                    for neib in val:
                        # address/ tag/ ipv6_address to neighbor_address
                        if neib.get("address"):
                            neib["neighbor_address"] = neib.pop("address")
                        if neib.get("tag"):
                            neib["neighbor_address"] = neib.pop("tag")
                        if neib.get("ipv6_address"):
                            neib["neighbor_address"] = neib.pop("ipv6_address")
                        if neib.get("ipv6_adddress"):
                            neib["neighbor_address"] = neib.pop("ipv6_adddress")
                        # prefix_list and prefix_lists
                        if neib.get("prefix_list"):  # deprecated made list
                            neib["prefix_lists"] = [neib.pop("prefix_list")]
                        if neib.get("prefix_lists"):
                            neib["prefix_lists"] = {
                                str(i[p_key["prefix_lists"]]): i for i in neib.get("prefix_lists")
                            }
                        # route_map and route_maps
                        if neib.get("route_map"):  # deprecated made list
                            neib["route_maps"] = [neib.pop("route_map")]
                        if neib.get("route_maps"):
                            neib["route_maps"] = {
                                str(i[p_key["route_maps"]]): i for i in neib.get("route_maps")
                            }
                        # slow_peer to slow_peer_options
                        if neib.get("slow_peer"):  # only one slow_peer is allowed
                            neib["slow_peer_options"] = neib.pop("slow_peer")[0]
                        # we can skip deprecating these by handling the int to str conversion here
                        # int to float is not considered considering the size of as numbers
                        if neib.get("remote_as"):
                            neib["remote_as"] = str(neib.get("remote_as"))
                        if neib.get("local_as") and neib.get("local_as", {}).get("number"):
                            neib["local_as"]["number"] = str(neib["local_as"]["number"])
                        # make dict neighbors dict
                        tmp[neib[p_key[k]]] = neib
                    _af["neighbors"] = tmp
                # make dict networks dict
                elif k == "network" or k == "networks":
                    _af["networks"] = {str(i[p_key[k]]): i for i in tval}
                # make dict aggregate_addresses dict
                elif k == "aggregate_address" or k == "aggregate_addresses":
                    _af["aggregate_addresses"] = {str(i[p_key[k]]): i for i in tval}
                # slow_peer to slow_peer_options
                elif k == "bgp":
                    _af["bgp"] = val
                    if val.get("slow_peer"):  # only one slow_peer is allowed
                        _af["bgp"]["slow_peer_options"] = _af["bgp"].pop("slow_peer")[0]
                # keep single dict to compare redistribute
                elif k == "redistribute":
                    _redist = {}
                    for i in tval:
                        # establish elif sections for future protocols
                        # if necessary
                        if any(x in ["ospf", "ospfv3"] for x in i):
                            for ospf_version in ["ospf", "ospfv3"]:
                                if i.get(ospf_version):
                                    _i = i[ospf_version]

                                    # Start handle deprecates
                                    if _i.get("match"):
                                        for depr in [
                                            "external",
                                            "nssa_external",
                                            "type_1",
                                            "type_2",
                                        ]:
                                            if depr in _i["match"].keys():
                                                val = _i["match"].pop(depr, False)
                                                if depr.startswith("type"):
                                                    # map deprecated nssa_external type to new option
                                                    if "nssa_externals" in _i["match"].keys():
                                                        _i["match"]["nssa_externals"][depr] = val
                                                    else:
                                                        _i["match"]["nssa_externals"] = {
                                                            depr: val,
                                                        }
                                                elif depr in ["external", "nssa_external"]:
                                                    # deprecated external and nssa_external are boolean
                                                    # so both types mapped to true
                                                    _i["match"][depr + "s"] = {
                                                        "type_1": True,
                                                        "type_2": True,
                                                    }
                                    # End handle deprecates

                                    if ospf_version not in _redist:
                                        _redist[ospf_version] = {}

                                    _redist[ospf_version].update(
                                        {
                                            str(_i[p_key[ospf_version]]): dict(_i.items()),
                                        },
                                    )
                                    break
                        else:
                            _redist.update(i)
                    _af["redistribute"] = _redist
                else:
                    _af[k] = tval
            # make distinct address family entires
            af_data[af.get("afi", "") + "_" + af.get("safi", "") + "_" + af.get("vrf", "")] = _af

        return af_data

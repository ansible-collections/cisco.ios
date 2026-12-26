#
# (c) 2019, Ansible by Red Hat, inc
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
#

from __future__ import absolute_import, division, print_function


__metaclass__ = type
from textwrap import dedent
from unittest.mock import patch

from ansible.module_utils.connection import ConnectionError

from ansible_collections.cisco.ios.plugins.modules import ios_bgp_address_family
from ansible_collections.cisco.ios.tests.unit.modules.utils import set_module_args

from .ios_module import TestIosModule


class TestIosBgpAddressFamilyModule(TestIosModule):
    module = ios_bgp_address_family

    def setUp(self):
        super(TestIosBgpAddressFamilyModule, self).setUp()

        self.mock_get_resource_connection_facts = patch(
            "ansible_collections.ansible.netcommon.plugins.module_utils.network.common.rm_base.resource_module_base."
            "get_resource_connection",
        )
        self.get_resource_connection_facts = self.mock_get_resource_connection_facts.start()

        self.mock_execute_show_command = patch(
            "ansible_collections.cisco.ios.plugins.module_utils.network.ios.facts.bgp_address_family.bgp_address_family."
            "Bgp_address_familyFacts.get_bgp_address_family_data",
        )
        self.execute_show_command = self.mock_execute_show_command.start()

    def tearDown(self):
        super(TestIosBgpAddressFamilyModule, self).tearDown()
        self.mock_get_resource_connection_facts.stop()
        self.mock_execute_show_command.stop()

    def test_ios_bgp_address_family_merged(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 password 7 021E015232511520495706
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )

        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            vrf="blue",
                            aggregate_addresses=[
                                dict(
                                    address="192.0.3.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            bgp=dict(
                                dampening=dict(
                                    penalty_half_time=10,
                                    reuse_route_val=10,
                                    suppress_route_val=10,
                                    max_suppress=10,
                                ),
                            ),
                            neighbors=[
                                dict(
                                    neighbor_address="198.51.100.1",
                                    remote_as="65.11",
                                    route_maps=[
                                        dict(name="test-route-out", out="true"),
                                    ],
                                    prefix_lists=[
                                        dict(name="AS65100-PREFIX-OUT", out="true"),
                                    ],
                                ),
                            ],
                        ),
                        dict(
                            afi="nsap",
                            bgp=dict(aggregate_timer=20, dmzlink_bw=True, scan_time=10),
                            default_metric=10,
                            networks=[
                                dict(address="192.0.1.1", route_map="test_route"),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 multicast vrf blue",
            "bgp dampening 10 10 10 10",
            "aggregate-address 192.0.3.1 255.255.255.255 as-confed-set",
            "exit-address-family",
            "address-family nsap",
            "bgp aggregate-timer 20",
            "bgp dmzlink-bw",
            "bgp scan-time 10",
            "neighbor 198.51.100.1 remote-as 65.11",
            "neighbor 198.51.100.1 route-map test-route-out out",
            "network 192.0.1.1 route-map test_route",
            "default-metric 10",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_merged_2(self):
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            vrf="blue",
                            neighbor=[
                                dict(
                                    address="192.0.3.1",
                                    remote_as=65001,
                                    soft_reconfiguration=True,
                                    prefix_list=dict(name="PREFIX-OUT", out=True),
                                    password_options=dict(
                                        encryption=7,
                                        pass_key="021E015232511520495706",
                                    ),
                                ),
                            ],
                            network=[dict(address="192.0.3.1", mask="255.255.255.0")],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 vrf blue",
            "neighbor 192.0.3.1 remote-as 65001",
            "neighbor 192.0.3.1 password 7 021E015232511520495706",
            "neighbor 192.0.3.1 prefix-list PREFIX-OUT out",
            "neighbor 192.0.3.1 soft-reconfiguration inbound",
            "network 192.0.3.1 mask 255.255.255.0",
            "exit-address-family",
        ]

        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_merged_idempotent(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
              maximum-secondary-paths eibgp 2
              maximum-paths 12
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 10.64760
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 as-override split-horizon
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config={
                    "address_family": [
                        {
                            "afi": "ipv4",
                            "bgp": {"redistribute_internal": True},
                            "maximum_paths": {"paths": 12},
                            "maximum_secondary_paths": {"eibgp": 2},
                            "neighbors": [
                                {
                                    "neighbor_address": "TEST-PEER-GROUP",
                                    "nexthop_self": {"all": True},
                                    "send_community": {"set": True},
                                },
                                {"activate": True, "neighbor_address": "2001:db8::1"},
                            ],
                            "redistribute": [{"connected": {"set": True}}],
                        },
                        {
                            "afi": "ipv4",
                            "aggregate_addresses": [
                                {
                                    "address": "192.0.3.1",
                                    "as_confed_set": True,
                                    "netmask": "255.255.255.255",
                                },
                            ],
                            "default_metric": 12,
                            "distance": {"external": 10, "internal": 10, "local": 100},
                            "networks": [
                                {
                                    "address": "198.51.111.11",
                                    "mask": "255.255.255.255",
                                    "route_map": "test",
                                },
                            ],
                            "safi": "multicast",
                            "table_map": {"filter": True, "name": "test_tableMap"},
                        },
                        {
                            "afi": "ipv4",
                            "bgp": {
                                "dampening": {
                                    "max_suppress": 5,
                                    "penalty_half_time": 1,
                                    "reuse_route_val": 10,
                                    "suppress_route_val": 100,
                                },
                                "dmzlink_bw": True,
                                "soft_reconfig_backup": True,
                            },
                            "safi": "mdt",
                        },
                        {
                            "afi": "ipv4",
                            "aggregate_addresses": [
                                {
                                    "address": "192.0.2.1",
                                    "as_confed_set": True,
                                    "netmask": "255.255.255.255",
                                },
                            ],
                            "bgp": {
                                "aggregate_timer": 10,
                                "dampening": {
                                    "max_suppress": 1,
                                    "penalty_half_time": 1,
                                    "reuse_route_val": 1,
                                    "suppress_route_val": 1,
                                },
                                "slow_peer_options": {"detection": {"threshold": 150}},
                            },
                            "neighbors": [
                                {
                                    "activate": True,
                                    "aigp": {
                                        "send": {
                                            "cost_community": {
                                                "id": 100,
                                                "poi": {
                                                    "igp_cost": True,
                                                    "transitive": True,
                                                },
                                            },
                                        },
                                    },
                                    "local_as": {"number": "10.64760", "set": True},
                                    "neighbor_address": "198.51.100.1",
                                    "nexthop_self": {"all": True},
                                    "prefix_lists": [
                                        {"name": "AS65100-PREFIX-OUT", "out": True},
                                    ],
                                    "remote_as": 10,
                                    "route_maps": [{"name": "test-out", "out": True}],
                                    "route_server_client": True,
                                    "slow_peer_options": {
                                        "detection": {"threshold": 150},
                                    },
                                },
                            ],
                            "networks": [
                                {
                                    "address": "198.51.110.10",
                                    "backdoor": True,
                                    "mask": "255.255.255.255",
                                },
                            ],
                            "safi": "multicast",
                            "vrf": "blue",
                        },
                    ],
                    "as_number": "65000",
                },
                state="merged",
            ),
        )
        self.execute_module(changed=False)

    def test_ios_bgp_address_family_replaced(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )

        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            vrf="blue",
                            aggregate_address=[
                                dict(
                                    address="192.0.2.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            bgp=dict(
                                aggregate_timer=10,
                                slow_peer=[dict(detection=dict(threshold=200))],
                            ),
                            redistribute=[dict(connected=dict(metric=10))],
                            neighbor=[
                                dict(
                                    address="198.51.110.1",
                                    activate=True,
                                    remote_as=200,
                                    route_maps=[
                                        dict(name="test-replaced-route", out=True),
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 multicast vrf blue",
            "no bgp dampening 1 1 1 1",
            "bgp slow-peer detection threshold 200",
            "redistribute connected metric 10",
            "neighbor 198.51.110.1 activate",
            "neighbor 198.51.110.1 remote-as 200",
            "neighbor 198.51.110.1 route-map test-replaced-route out",
            "no neighbor 198.51.100.1",
            "no network 198.51.110.10 mask 255.255.255.255 backdoor",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_replaced_idempotent(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.10 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            vrf="blue",
                            aggregate_address=[
                                dict(
                                    address="192.0.2.10",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            bgp=dict(
                                aggregate_timer=10,
                                dampening=dict(
                                    penalty_half_time=1,
                                    reuse_route_val=1,
                                    suppress_route_val=1,
                                    max_suppress=1,
                                ),
                                slow_peer=[dict(detection=dict(threshold=150))],
                            ),
                            neighbor=[
                                dict(
                                    activate=True,
                                    address="198.51.100.1",
                                    aigp=dict(
                                        send=dict(
                                            cost_community=dict(
                                                id=100,
                                                poi=dict(
                                                    igp_cost=True,
                                                    transitive=True,
                                                ),
                                            ),
                                        ),
                                    ),
                                    nexthop_self=dict(all=True),
                                    prefix_lists=[
                                        dict(name="AS65100-PREFIX-OUT", out="true"),
                                    ],
                                    slow_peer=[dict(detection=dict(threshold=150))],
                                    remote_as=10,
                                    local_as=dict(number=20),
                                    route_maps=[dict(name="test-out", out=True)],
                                    route_server_client=True,
                                ),
                            ],
                            network=[
                                dict(
                                    address="198.51.110.10",
                                    mask="255.255.255.255",
                                    backdoor=True,
                                ),
                            ],
                        ),
                        dict(
                            afi="ipv4",
                            safi="mdt",
                            bgp=dict(
                                dmzlink_bw=True,
                                dampening=dict(
                                    penalty_half_time=1,
                                    reuse_route_val=10,
                                    suppress_route_val=100,
                                    max_suppress=5,
                                ),
                                soft_reconfig_backup=True,
                            ),
                        ),
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            aggregate_address=[
                                dict(
                                    address="192.0.3.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            default_metric=12,
                            distance=dict(external=10, internal=10, local=100),
                            network=[
                                dict(
                                    address="198.51.111.11",
                                    mask="255.255.255.255",
                                    route_map="test",
                                ),
                            ],
                            table_map=dict(name="test_tableMap", filter=True),
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        self.execute_module(changed=False, commands=[])

    def test_ios_bgp_address_family_overridden_idempotent(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 as-override split-horizon
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            bgp=dict(redistribute_internal=True),
                            redistribute=[
                                dict(connected=dict(set=True)),
                                dict(
                                    ospf=dict(
                                        process_id=200,
                                        metric=100,
                                        match=dict(
                                            internal=True,
                                            externals=dict(
                                                type_1=True,
                                                type_2=True,
                                            ),
                                        ),
                                    ),
                                ),
                            ],
                            neighbor=[
                                dict(
                                    tag="TEST-PEER-GROUP",
                                    nexthop_self=dict(all=True),
                                    send_community=dict(set=True),
                                ),
                                dict(ipv6_address="2001:db8::1", activate=True),
                            ],
                        ),
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            vrf="blue",
                            aggregate_address=[
                                dict(
                                    address="192.0.2.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            bgp=dict(
                                aggregate_timer=10,
                                dampening=dict(
                                    penalty_half_time=1,
                                    reuse_route_val=1,
                                    suppress_route_val=1,
                                    max_suppress=1,
                                ),
                                slow_peer=[dict(detection=dict(threshold=150))],
                            ),
                            neighbor=[
                                dict(
                                    activate=True,
                                    address="198.51.100.1",
                                    as_override=dict(set=True, split_horizon=True),
                                    aigp=dict(
                                        send=dict(
                                            cost_community=dict(
                                                id=100,
                                                poi=dict(
                                                    igp_cost=True,
                                                    transitive=True,
                                                ),
                                            ),
                                        ),
                                    ),
                                    nexthop_self=dict(all=True),
                                    prefix_lists=[
                                        dict(name="AS65100-PREFIX-OUT", out="true"),
                                    ],
                                    slow_peer=[dict(detection=dict(threshold=150))],
                                    remote_as=10,
                                    local_as=dict(number=20),
                                    route_maps=[dict(name="test-out", out=True)],
                                    route_server_client=True,
                                ),
                            ],
                            network=[
                                dict(
                                    address="198.51.110.10",
                                    mask="255.255.255.255",
                                    backdoor=True,
                                ),
                            ],
                        ),
                        dict(
                            afi="ipv4",
                            safi="mdt",
                            bgp=dict(
                                dmzlink_bw=True,
                                dampening=dict(
                                    penalty_half_time=1,
                                    reuse_route_val=10,
                                    suppress_route_val=100,
                                    max_suppress=5,
                                ),
                                soft_reconfig_backup=True,
                            ),
                        ),
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            aggregate_address=[
                                dict(
                                    address="192.0.3.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            default_metric=12,
                            distance=dict(external=10, internal=10, local=100),
                            network=[
                                dict(
                                    address="198.51.111.11",
                                    mask="255.255.255.255",
                                    route_map="test",
                                ),
                            ],
                            table_map=dict(name="test_tableMap", filter=True),
                        ),
                    ],
                ),
                state="overridden",
            ),
        )

        self.execute_module(changed=False, commands=[])

    def test_ios_bgp_address_family_deleted(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             neighbor 2001:db8::1 remote-as 100
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )
        set_module_args(dict(state="deleted"))
        commands = [
            "router bgp 65000",
            "no address-family ipv4 unicast",
            "no address-family ipv4 multicast vrf blue",
            "no address-family ipv4 mdt",
            "no address-family ipv4 multicast",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_delete_without_config(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(afi="ipv4", safi="multicast"),
                        dict(afi="ipv4", safi="mdt"),
                    ],
                ),
                state="deleted",
            ),
        )
        commands = [
            "router bgp 65000",
            "no address-family ipv4 mdt",
            "no address-family ipv4 multicast",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_rendered(self):
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            vrf="blue",
                            maximum_paths=dict(paths=12),
                            maximum_secondary_paths=dict(eibgp=2),
                            aggregate_address=[
                                dict(
                                    address="192.0.2.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            bgp=dict(
                                dampening=dict(
                                    penalty_half_time=1,
                                    reuse_route_val=1,
                                    suppress_route_val=1,
                                    max_suppress=1,
                                ),
                            ),
                            neighbor=[
                                dict(
                                    activate=True,
                                    address="198.51.100.1",
                                    as_override=dict(set=True, split_horizon=True),
                                    aigp=dict(
                                        send=dict(
                                            cost_community=dict(
                                                id=100,
                                                poi=dict(
                                                    igp_cost=True,
                                                    transitive=True,
                                                ),
                                            ),
                                        ),
                                    ),
                                    slow_peer=[dict(detection=dict(threshold=150))],
                                    remote_as=10,
                                    route_maps=[dict(name="test-route", out=True)],
                                    route_server_client=True,
                                ),
                            ],
                            network=[
                                dict(
                                    address="198.51.110.10",
                                    mask="255.255.255.255",
                                    backdoor=True,
                                ),
                            ],
                        ),
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            aggregate_address=[
                                dict(
                                    address="192.0.3.1",
                                    netmask="255.255.255.255",
                                    as_confed_set=True,
                                ),
                            ],
                            default_metric=12,
                            distance=dict(external=10, internal=10, local=100),
                            network=[
                                dict(
                                    address="198.51.111.11",
                                    mask="255.255.255.255",
                                    route_map="test",
                                ),
                            ],
                            table_map=dict(name="test_tableMap", filter=True),
                            snmp=dict(
                                context=dict(
                                    user=dict(
                                        name="abc",
                                        access=dict(ipv6="ipcal"),
                                        credential=True,
                                        encrypted=True,
                                    ),
                                    name="testsnmp",
                                ),
                            ),
                        ),
                    ],
                ),
                state="rendered",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 multicast vrf blue",
            "bgp dampening 1 1 1 1",
            "maximum-secondary-paths eibgp 2",
            "maximum-paths 12",
            "neighbor 198.51.100.1 remote-as 10",
            "neighbor 198.51.100.1 activate",
            "neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive",
            "neighbor 198.51.100.1 route-map test-route out",
            "neighbor 198.51.100.1 as-override split-horizon",
            "neighbor 198.51.100.1 route-server-client",
            "neighbor 198.51.100.1 slow-peer detection threshold 150",
            "network 198.51.110.10 mask 255.255.255.255 backdoor",
            "aggregate-address 192.0.2.1 255.255.255.255 as-confed-set",
            "exit-address-family",
            "address-family ipv4 multicast",
            "network 198.51.111.11 mask 255.255.255.255 route-map test",
            "aggregate-address 192.0.3.1 255.255.255.255 as-confed-set",
            "default-metric 12",
            "distance bgp 10 10 100",
            "table-map test_tableMap filter",
            "snmp context testsnmp user abc credential encrypted access ipv6 ipcal",
            "exit-address-family",
        ]
        result = self.execute_module(changed=False)
        self.assertEqual(sorted(result["rendered"]), sorted(commands))

    def test_ios_bgp_address_family_parsed(self):
        set_module_args(
            dict(
                running_config=dedent(
                    """\
                    router bgp 65000
                     bgp log-neighbor-changes
                     bgp nopeerup-delay cold-boot 20
                     neighbor TEST-PEER-GROUP peer-group
                     neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
                     neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
                     !
                     address-family ipv4
                      bgp redistribute-internal
                      redistribute connected
                      redistribute ospf 200 metric 100 match internal external 1 external 2
                      neighbor TEST-PEER-GROUP send-community
                      neighbor TEST-PEER-GROUP next-hop-self all
                      neighbor 2001:db8::1 activate
                      maximum-secondary-paths eibgp 2
                      maximum-paths 12
                     !
                     address-family ipv4 multicast
                      table-map test_tableMap filter
                      network 198.51.111.11 mask 255.255.255.255 route-map test
                      aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
                      default-metric 12
                      distance bgp 10 10 100
                     exit-address-family
                     !
                     address-family ipv4 mdt
                      bgp dampening 1 10 100 5
                      bgp dmzlink-bw
                      bgp soft-reconfig-backup
                     exit-address-family
                     !
                     address-family ipv4 multicast vrf blue
                      bgp aggregate-timer 10
                      bgp slow-peer detection threshold 150
                      bgp dampening 1 1 1 1
                      network 198.51.110.10 mask 255.255.255.255 backdoor
                      aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
                      neighbor 198.51.100.1 remote-as 10
                      neighbor 198.51.100.1 local-as 20
                      neighbor 198.51.100.1 activate
                      neighbor 198.51.100.1 next-hop-self all
                      neighbor 198.51.100.1 password 7 021E015232511520495706
                      neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
                      neighbor 198.51.100.1 route-server-client
                      neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
                      neighbor 198.51.100.1 slow-peer detection threshold 150
                      neighbor 198.51.100.1 route-map test-out out
                     exit-address-family
                    """,
                ),
                state="parsed",
            ),
        )
        result = self.execute_module(changed=False)
        parsed_list = {
            "as_number": "65000",
            "address_family": [
                {
                    "afi": "ipv4",
                    "bgp": {"redistribute_internal": True},
                    "redistribute": [
                        {"connected": {"set": True}},
                        {
                            "ospf": {
                                "process_id": 200,
                                "metric": 100,
                                "match": {
                                    "internal": True,
                                    "externals": {"type_1": True, "type_2": True},
                                },
                            },
                        },
                    ],
                    "neighbors": [
                        {
                            "send_community": {"set": True},
                            "nexthop_self": {"all": True},
                            "neighbor_address": "TEST-PEER-GROUP",
                        },
                        {"neighbor_address": "2001:db8::1", "activate": True},
                    ],
                    # --- CHANGE: Key order adjusted to match desired output ---
                    "maximum_secondary_paths": {"eibgp": 2},
                    "maximum_paths": {"paths": 12},
                    # --- CHANGE: 'safi' key added ---
                    "safi": "unicast",
                },
                {
                    # Second address-family (ipv4 multicast) - NO CHANGES
                    "afi": "ipv4",
                    "safi": "multicast",
                    "table_map": {"name": "test_tableMap", "filter": True},
                    "networks": [
                        {
                            "address": "198.51.111.11",
                            "mask": "255.255.255.255",
                            "route_map": "test",
                        },
                    ],
                    "aggregate_addresses": [
                        {
                            "address": "192.0.3.1",
                            "netmask": "255.255.255.255",
                            "as_confed_set": True,
                        },
                    ],
                    "default_metric": 12,
                    "distance": {"external": 10, "internal": 10, "local": 100},
                },
                {
                    # Third address-family (ipv4 mdt) - NO CHANGES
                    "afi": "ipv4",
                    "safi": "mdt",
                    "bgp": {
                        "dampening": {
                            "penalty_half_time": 1,
                            "reuse_route_val": 10,
                            "suppress_route_val": 100,
                            "max_suppress": 5,
                        },
                        "dmzlink_bw": True,
                        "soft_reconfig_backup": True,
                    },
                },
                {
                    # Fourth address-family (ipv4 multicast vrf blue)
                    "afi": "ipv4",
                    "safi": "multicast",
                    "vrf": "blue",
                    "bgp": {
                        "aggregate_timer": 10,
                        "slow_peer_options": {"detection": {"threshold": 150}},
                        "dampening": {
                            "penalty_half_time": 1,
                            "reuse_route_val": 1,
                            "suppress_route_val": 1,
                            "max_suppress": 1,
                        },
                    },
                    "networks": [
                        {
                            "address": "198.51.110.10",
                            "mask": "255.255.255.255",
                            "backdoor": True,
                        },
                    ],
                    "aggregate_addresses": [
                        {
                            "address": "192.0.2.1",
                            "netmask": "255.255.255.255",
                            "as_confed_set": True,
                        },
                    ],
                    "neighbors": [
                        {
                            "remote_as": "10",
                            "local_as": {"set": True, "number": "20"},
                            # --- CHANGE: Key order adjusted to match desired output ---
                            "neighbor_address": "198.51.100.1",
                            "activate": True,
                            "nexthop_self": {"all": True},
                            "aigp": {
                                "send": {
                                    "cost_community": {
                                        "id": 100,
                                        "poi": {"igp_cost": True, "transitive": True},
                                    },
                                },
                            },
                            "password_options": {
                                "encryption": 7,
                                "pass_key": "021E015232511520495706",
                            },
                            "route_server_client": True,
                            "prefix_lists": [{"name": "AS65100-PREFIX-OUT", "out": True}],
                            "slow_peer_options": {"detection": {"threshold": 150}},
                            "route_maps": [{"name": "test-out", "out": True}],
                        },
                    ],
                },
            ],
        }
        self.assertEqual(parsed_list, result["parsed"])

    def test_ios_bgp_address_family_merged_multiple_neighbor(self):
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbor=[
                                dict(
                                    address="192.31.39.212",
                                    soft_reconfiguration=True,
                                    activate=True,
                                ),
                                dict(
                                    address="192.31.47.206",
                                    soft_reconfiguration=True,
                                    activate=True,
                                ),
                            ],
                            network=[
                                dict(address="192.0.3.1", mask="255.255.255.0"),
                                dict(address="192.0.2.1", mask="255.255.255.0"),
                                dict(address="192.0.4.1", mask="255.255.255.0"),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 unicast",
            "neighbor 192.31.39.212 activate",
            "neighbor 192.31.39.212 soft-reconfiguration inbound",
            "neighbor 192.31.47.206 activate",
            "neighbor 192.31.47.206 soft-reconfiguration inbound",
            "network 192.0.3.1 mask 255.255.255.0",
            "network 192.0.2.1 mask 255.255.255.0",
            "network 192.0.4.1 mask 255.255.255.0",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_overridden_multiple_neighbor(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             bgp nopeerup-delay cold-boot 20
             neighbor TEST-PEER-GROUP peer-group
             neighbor 2001:db8::1 peer-group TEST-PEER-GROUP
             neighbor 2001:db8::1 description TEST-PEER-GROUP-DESCRIPTION
             !
             address-family ipv4
              bgp redistribute-internal
              redistribute connected
              redistribute ospf 200 metric 100 match internal external 1 external 2
              neighbor TEST-PEER-GROUP send-community
              neighbor TEST-PEER-GROUP next-hop-self all
              neighbor 2001:db8::1 activate
             !
             address-family ipv4 multicast
              table-map test_tableMap filter
              network 198.51.111.11 mask 255.255.255.255 route-map test
              aggregate-address 192.0.3.1 255.255.255.255 as-confed-set
              redistribute ospf 200 metric 100 match internal external 1 external 2
              default-metric 12
              distance bgp 10 10 100
             exit-address-family
             !
             address-family ipv4 mdt
              bgp dampening 1 10 100 5
              bgp dmzlink-bw
              bgp soft-reconfig-backup
             exit-address-family
             !
             address-family ipv4 multicast vrf blue
              bgp aggregate-timer 10
              bgp slow-peer detection threshold 150
              bgp dampening 1 1 1 1
              network 198.51.110.10 mask 255.255.255.255 backdoor
              aggregate-address 192.0.2.1 255.255.255.255 as-confed-set
              neighbor 198.51.100.1 remote-as 10
              neighbor 198.51.100.1 local-as 20
              neighbor 198.51.100.1 activate
              neighbor 198.51.100.1 next-hop-self all
              neighbor 198.51.100.1 aigp send cost-community 100 poi igp-cost transitive
              neighbor 198.51.100.1 route-server-client
              neighbor 198.51.100.1 prefix-list AS65100-PREFIX-OUT out
              neighbor 198.51.100.1 slow-peer detection threshold 150
              neighbor 198.51.100.1 route-map test-out out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbor=[
                                dict(
                                    address="192.31.39.212",
                                    soft_reconfiguration=True,
                                    activate=True,
                                ),
                                dict(
                                    address="192.31.47.206",
                                    soft_reconfiguration=True,
                                    activate=True,
                                ),
                            ],
                            network=[
                                dict(address="192.0.3.1", mask="255.255.255.0"),
                                dict(address="192.0.2.1", mask="255.255.255.0"),
                                dict(address="192.0.4.1", mask="255.255.255.0"),
                            ],
                        ),
                    ],
                ),
                state="overridden",
            ),
        )
        commands = [
            "router bgp 65000",
            "no neighbor TEST-PEER-GROUP",
            "no neighbor 2001:db8::1",
            "no neighbor 198.51.100.1",
            "address-family ipv4 multicast",
            "no default-metric 12",
            "no distance bgp 10 10 100",
            "no redistribute ospf 200",
            "no table-map test_tableMap filter",
            "no network 198.51.111.11 mask 255.255.255.255 route-map test",
            "no aggregate-address 192.0.3.1 255.255.255.255 as-confed-set",
            "exit-address-family",
            "address-family ipv4 mdt",
            "no bgp dmzlink-bw",
            "no bgp soft-reconfig-backup",
            "no bgp dampening 1 10 100 5",
            "exit-address-family",
            "address-family ipv4 multicast vrf blue",
            "no bgp aggregate-timer 10",
            "no bgp dampening 1 1 1 1",
            "no bgp slow-peer detection threshold 150",
            "no network 198.51.110.10 mask 255.255.255.255 backdoor",
            "no aggregate-address 192.0.2.1 255.255.255.255 as-confed-set",
            "exit-address-family",
            "address-family ipv4 unicast",
            "no bgp redistribute-internal",
            "no redistribute connected",
            "no redistribute ospf 200",
            "neighbor 192.31.39.212 activate",
            "neighbor 192.31.39.212 soft-reconfiguration inbound",
            "neighbor 192.31.47.206 activate",
            "neighbor 192.31.47.206 soft-reconfiguration inbound",
            "network 192.0.3.1 mask 255.255.255.0",
            "network 192.0.2.1 mask 255.255.255.0",
            "network 192.0.4.1 mask 255.255.255.0",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_ipv6_replaced(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             neighbor 2001:db8::1 remote-as 65002
             !
             address-family ipv6 unicast
              aggregate-address 2001:DB8:1234::/48 summary-only
              aggregate-address 2001:DB8:2::/48 as-set
              neighbor 2001:db8::1 activate
            exit-address-family
            """,
        )

        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv6",
                            safi="unicast",
                            aggregate_addresses=[
                                dict(
                                    address="2001:db8:cd::/48",
                                    summary_only=True,
                                ),
                            ],
                            neighbors=[
                                dict(
                                    neighbor_address="2001:db8::2",
                                    activate=True,
                                    remote_as=65003,
                                    description="New-IPv6-Neighbor",
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )

        commands = [
            "router bgp 65000",
            "address-family ipv6 unicast",
            "aggregate-address 2001:db8:cd::/48 summary-only",
            "neighbor 2001:db8::2 activate",
            "neighbor 2001:db8::2 remote-as 65003",
            "neighbor 2001:db8::2 description New-IPv6-Neighbor",
            "no aggregate-address 2001:DB8:2::/48 as-set",
            "no aggregate-address 2001:DB8:1234::/48 summary-only",
            "no neighbor 2001:db8::1",
            "exit-address-family",
        ]

        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_ipv6_merged(self):
        """Test IPv6 BGP configuration - merged state"""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             !
             address-family ipv6 unicast
              aggregate-address 2001:DB8:1111::/48 as-set
              neighbor 2001:db8::1 remote-as 65002
              neighbor 2001:db8::1 activate
             exit-address-family
            """,
        )

        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv6",
                            safi="unicast",
                            aggregate_addresses=[
                                dict(
                                    address="2001:DB8:2222::/48",
                                    summary_only=True,
                                ),
                            ],
                            neighbors=[
                                dict(
                                    neighbor_address="2001:db8::2",
                                    activate=True,
                                    remote_as=65003,
                                ),
                            ],
                            networks=[
                                dict(address="2001:DB8:FEED::/64"),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )

        commands = [
            "router bgp 65000",
            "address-family ipv6 unicast",
            "aggregate-address 2001:DB8:2222::/48 summary-only",
            "neighbor 2001:db8::2 remote-as 65003",
            "neighbor 2001:db8::2 activate",
            "network 2001:DB8:FEED::/64",
            "exit-address-family",
        ]

        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_ipv6_overridden(self):
        """Test IPv6 BGP configuration - overridden state"""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             !
             address-family ipv4 unicast
              neighbor 192.0.2.1 remote-as 65001
              neighbor 192.0.2.1 activate
             exit-address-family
             !
             address-family ipv6 unicast
              aggregate-address 2001:DB8:OLD::/48 as-set
              neighbor 2001:db8::OLD remote-as 65002
              neighbor 2001:db8::OLD activate
             exit-address-family
            """,
        )

        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv6",
                            safi="unicast",
                            aggregate_addresses=[
                                dict(
                                    address="2001:DB8:NEW::/48",
                                    summary_only=True,
                                ),
                            ],
                            neighbors=[
                                dict(
                                    neighbor_address="2001:db8::NEW",
                                    activate=True,
                                    remote_as=65003,
                                ),
                            ],
                        ),
                    ],
                ),
                state="overridden",
            ),
        )
        commands = [
            "router bgp 65000",
            "no neighbor 192.0.2.1",
            "address-family ipv6 unicast",
            "no aggregate-address 2001:DB8:OLD::/48 as-set",
            "no neighbor 2001:db8::OLD",
            "aggregate-address 2001:DB8:NEW::/48 summary-only",
            "neighbor 2001:db8::NEW remote-as 65003",
            "neighbor 2001:db8::NEW activate",
            "exit-address-family",
        ]

        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_merged_l2vpn_vpls(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 12345
             bgp log-neighbor-changes
            """,
        )

        set_module_args(
            dict(
                config=dict(
                    as_number="12345",
                    address_family=[
                        dict(
                            afi="l2vpn",
                            safi="vpls",
                            neighbors=[
                                dict(
                                    neighbor_address="192.168.2.1",
                                    activate=True,
                                ),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 12345",
            "address-family l2vpn vpls",
            "neighbor 192.168.2.1 activate",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    @patch(
        "ansible_collections.ansible.netcommon.plugins.module_utils.network.common."
        "rm_base.resource_module.ResourceModule.run_commands",
    )
    def test_ios_bgp_address_family_topology_init_error(self, mock_run):
        """Module should fail with a license hint when the device returns
        '% BGP: Error initializing topology'."""
        mock_run.side_effect = ConnectionError(
            "address-family l2vpn vpls\r\n% BGP: Error initializing topology",
        )
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(afi="l2vpn", safi="vpls"),
                    ],
                ),
                state="merged",
            ),
        )
        result = self.execute_module(failed=True)
        self.assertIn("Error initializing topology", result["msg"])
        self.assertIn("license", result["msg"])

    @patch(
        "ansible_collections.ansible.netcommon.plugins.module_utils.network.common."
        "rm_base.resource_module.ResourceModule.run_commands",
    )
    def test_ios_bgp_address_family_non_topology_connection_error(self, mock_run):
        """Non-topology ConnectionError should be re-raised, not swallowed."""
        mock_run.side_effect = ConnectionError("some other connection problem")
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(afi="l2vpn", safi="vpls"),
                    ],
                ),
                state="merged",
            ),
        )
        with self.assertRaises(ConnectionError):
            self.module.main()

    def test_ios_bgp_address_family_replaced_routemap_removed(self):
        """Regression: state=replaced must negate a route-map absent from want."""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             address-family ipv4
              neighbor 2.2.2.2 activate
              neighbor 2.2.2.2 route-map AS-PATH-PREPEND out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbors=[
                                dict(
                                    neighbor_address="2.2.2.2",
                                    activate=True,
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 unicast",
            "no neighbor 2.2.2.2 route-map AS-PATH-PREPEND out",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_replaced_routemap_moved(self):
        """Regression: moving a route-map from neighbor A to B must negate it on A."""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             address-family ipv4
              neighbor 1.1.1.1 activate
              neighbor 2.2.2.2 activate
              neighbor 2.2.2.2 route-map AS-PATH-PREPEND out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbors=[
                                dict(
                                    neighbor_address="2.2.2.2",
                                    activate=True,
                                ),
                                dict(
                                    neighbor_address="1.1.1.1",
                                    activate=True,
                                    route_maps=[
                                        dict(name="AS-PATH-PREPEND", out=True),
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 unicast",
            "no neighbor 2.2.2.2 route-map AS-PATH-PREPEND out",
            "neighbor 1.1.1.1 route-map AS-PATH-PREPEND out",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_replaced_routemap_partial_removal(self):
        """Regression: keep in-direction route-map but negate out-direction absent from want."""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             address-family ipv4
              neighbor 2.2.2.2 activate
              neighbor 2.2.2.2 route-map INBOUND-MAP in
              neighbor 2.2.2.2 route-map OUTBOUND-MAP out
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbors=[
                                dict(
                                    neighbor_address="2.2.2.2",
                                    activate=True,
                                    route_maps=[
                                        {"name": "INBOUND-MAP", "in": True},
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 unicast",
            "no neighbor 2.2.2.2 route-map OUTBOUND-MAP out",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(sorted(result["commands"]), sorted(commands))

    def test_ios_bgp_address_family_remote_as_global_idempotent(self):
        """Regression — specifying remote_as for a neighbor must not generate
        spurious commands when the device already has ``neighbor X remote-as Y``
        at the BGP global level (one leading space).  The getval regex was previously
        anchored to two leading spaces (address-family context only), so have.remote_as
        was always None and compare() emitted the command on every run."""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             neighbor 192.0.2.1 remote-as 100
             !
             address-family ipv4
              neighbor 192.0.2.1 activate
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbors=[
                                dict(
                                    neighbor_address="192.0.2.1",
                                    activate=True,
                                    remote_as="100",
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        self.execute_module(changed=False, commands=[])

    def test_ios_bgp_address_family_inherit_peer_session_global_idempotent(self):
        """Regression — specifying inherit_peer_session for a neighbor must not
        generate spurious commands when the device already has
        ``neighbor X inherit peer-session Y`` at the BGP global level (one leading
        space). A peer-session template commonly supplies remote-as itself, so IOS
        stores this at global scope rather than inside an AF, same as remote-as.
        The getval regex was previously anchored to two leading spaces
        (address-family context only), so have.inherit_peer_session was always None
        and compare() emitted the command on every run."""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             neighbor 192.0.2.1 inherit peer-session MY-SESSION
             !
             address-family ipv4
              neighbor 192.0.2.1 activate
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            neighbors=[
                                dict(
                                    neighbor_address="192.0.2.1",
                                    activate=True,
                                    inherit_peer_session="MY-SESSION",
                                ),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        self.execute_module(changed=False, commands=[])

    def test_ios_bgp_address_family_inherit_peer_session_global_parsed(self):
        """A globally-inherited peer-session (one leading space) must still be
        surfaced in parsed/gathered facts, not silently dropped."""
        running_config = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             neighbor 192.0.2.1 inherit peer-session MY-SESSION
             !
             address-family ipv4
              neighbor 192.0.2.1 activate
             exit-address-family
            """,
        )
        set_module_args({"running_config": running_config, "state": "parsed"})
        parsed = self.execute_module(changed=False)["parsed"]
        global_neighbor = parsed["address_family"][0]["neighbors"][0]
        self.assertEqual(global_neighbor["inherit_peer_session"], "MY-SESSION")

    # ------------------------------------------------------------------ BMP

    BMP_VRF_CONFIG = dedent(
        """\
        router bgp 65000
         bgp log-neighbor-changes
         address-family ipv4 vrf VRF_A
          neighbor 192.0.2.50 remote-as 65050
          neighbor 192.0.2.50 activate
          neighbor 192.0.2.50 bmp-activate server 1 server 2
         exit-address-family
        """,
    )

    def _bmp_af_args(self, bmp_activate, state, remote_as="65050"):
        neighbor = {"neighbor_address": "192.0.2.50", "activate": True}
        if remote_as:
            neighbor["remote_as"] = remote_as
        if bmp_activate is not None:
            neighbor["bmp_activate"] = bmp_activate
        return {
            "config": {
                "as_number": "65000",
                "address_family": [{"afi": "ipv4", "vrf": "VRF_A", "neighbors": [neighbor]}],
            },
            "state": state,
        }

    def test_ios_bgp_address_family_bmp_parsed(self):
        set_module_args({"running_config": self.BMP_VRF_CONFIG, "state": "parsed"})
        parsed = self.execute_module(changed=False)["parsed"]
        neighbor = parsed["address_family"][0]["neighbors"][0]
        self.assertEqual(neighbor["bmp_activate"], {"servers": [1, 2]})

    def test_ios_bgp_address_family_bmp_parsed_all(self):
        set_module_args(
            {
                "running_config": self.BMP_VRF_CONFIG.replace("server 1 server 2", "all"),
                "state": "parsed",
            },
        )
        parsed = self.execute_module(changed=False)["parsed"]
        neighbor = parsed["address_family"][0]["neighbors"][0]
        self.assertEqual(neighbor["bmp_activate"], {"all": True})

    def test_ios_bgp_address_family_bmp_merged_idempotent(self):
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args({"servers": [2, 1]}, "merged"))
        self.execute_module(changed=False, commands=[])

    def test_ios_bgp_address_family_bmp_replaced_idempotent(self):
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args({"servers": [1, 2]}, "replaced"))
        self.execute_module(changed=False, commands=[])

    def test_ios_bgp_address_family_bmp_merged_new_neighbor(self):
        """bmp-activate must follow remote-as and activate for a new neighbor."""
        self.execute_show_command.return_value = "router bgp 65000\n bgp log-neighbor-changes\n"
        set_module_args(self._bmp_af_args({"servers": [1]}, "merged"))
        commands = self.execute_module(changed=True)["commands"]
        bmp = commands.index("neighbor 192.0.2.50 bmp-activate server 1")
        self.assertLess(commands.index("neighbor 192.0.2.50 remote-as 65050"), bmp)
        self.assertLess(commands.index("neighbor 192.0.2.50 activate"), bmp)

    def test_ios_bgp_address_family_bmp_merged_unites_servers(self):
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args({"servers": [3]}, "merged", remote_as=None))
        result = self.execute_module(changed=True)
        self.assertEqual(
            result["commands"],
            [
                "router bgp 65000",
                "address-family ipv4 vrf VRF_A",
                "no neighbor 192.0.2.50 bmp-activate",
                "neighbor 192.0.2.50 bmp-activate server 1 server 2 server 3",
                "exit-address-family",
            ],
        )

    def test_ios_bgp_address_family_bmp_merged_all_false_clears_activation(self):
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG.replace(
            "bmp-activate server 1 server 2",
            "bmp-activate all",
        )
        set_module_args(self._bmp_af_args({"all": False}, "merged", remote_as=None))
        result = self.execute_module(changed=True)
        self.assertEqual(
            result["commands"],
            [
                "router bgp 65000",
                "address-family ipv4 vrf VRF_A",
                "no neighbor 192.0.2.50 bmp-activate",
                "exit-address-family",
            ],
        )

    def test_ios_bgp_address_family_bmp_merged_all_wins(self):
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args({"all": True}, "merged", remote_as=None))
        result = self.execute_module(changed=True)
        self.assertIn("no neighbor 192.0.2.50 bmp-activate", result["commands"])
        self.assertIn("neighbor 192.0.2.50 bmp-activate all", result["commands"])

    def test_ios_bgp_address_family_bmp_replaced_changes_servers(self):
        """A change clears the old activation first because IOS-XE ignores a second bmp-activate."""
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args({"servers": [2]}, "replaced"))
        commands = self.execute_module(changed=True)["commands"]
        clear = commands.index("no neighbor 192.0.2.50 bmp-activate")
        self.assertLess(clear, commands.index("neighbor 192.0.2.50 bmp-activate server 2"))

    def test_ios_bgp_address_family_bmp_replaced_removes_activation(self):
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args(None, "replaced"))
        result = self.execute_module(changed=True)
        self.assertEqual(
            result["commands"],
            [
                "router bgp 65000",
                "address-family ipv4 vrf VRF_A",
                "no neighbor 192.0.2.50 bmp-activate",
                "exit-address-family",
            ],
        )

    def test_ios_bgp_address_family_bmp_neighbor_address_rejects_line_breaks(self):
        for line_break in ("\n", "\r"):
            with self.subTest(line_break=repr(line_break)):
                args = self._bmp_af_args({"servers": [1]}, "rendered")
                args["config"]["address_family"][0]["neighbors"][0]["neighbor_address"] = (
                    "192.0.2.99{0}neighbor 192.0.2.1".format(line_break)
                )
                set_module_args(args)
                result = self.execute_module(failed=True)
                self.assertIn(
                    "Neighbor address must not contain carriage returns or line feeds",
                    result["msg"],
                )

    def test_ios_bgp_address_family_bmp_activate_server_removed(self):
        """neighbors.bmp_activate.server was replaced by bmp_activate.servers."""
        self.execute_show_command.return_value = self.BMP_VRF_CONFIG
        set_module_args(self._bmp_af_args({"server": 3}, "merged"))
        result = self.execute_module(failed=True)
        self.assertIn("server", result["msg"])

    def test_ios_bgp_address_family_vrf_unicast_rendered(self):
        """Regression — IOS-XE rejects "address-family ipv4 unicast vrf X"
        with "% Invalid input detected". The setval previously always
        included safi, producing that invalid command whenever vrf was set
        with the default (unicast) safi. The correct form omits "unicast"
        when vrf is present."""
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            vrf="TEST_VRF",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    remote_as="300",
                                    activate=True,
                                ),
                            ],
                        ),
                    ],
                ),
                state="rendered",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 vrf TEST_VRF",
            "neighbor 172.19.10.255 remote-as 300",
            "neighbor 172.19.10.255 activate",
            "exit-address-family",
        ]
        result = self.execute_module(changed=False)
        self.assertEqual(result["rendered"], commands)

    def test_ios_bgp_address_family_vrf_non_unicast_safi_rendered(self):
        """A non-default safi (e.g. multicast) must still be rendered
        alongside vrf — only the default "unicast" safi is suppressed."""
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="multicast",
                            vrf="TEST_VRF",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    remote_as="300",
                                    activate=True,
                                ),
                            ],
                        ),
                    ],
                ),
                state="rendered",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 multicast vrf TEST_VRF",
            "neighbor 172.19.10.255 remote-as 300",
            "neighbor 172.19.10.255 activate",
            "exit-address-family",
        ]
        result = self.execute_module(changed=False)
        self.assertEqual(result["rendered"], commands)

    def test_ios_bgp_address_family_no_vrf_unicast_still_rendered(self):
        """Without vrf, "unicast" must still be rendered as before —
        the suppression only applies when vrf is also present."""
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    remote_as="300",
                                    activate=True,
                                ),
                            ],
                        ),
                    ],
                ),
                state="rendered",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 unicast",
            "neighbor 172.19.10.255 remote-as 300",
            "neighbor 172.19.10.255 activate",
            "exit-address-family",
        ]
        result = self.execute_module(changed=False)
        self.assertEqual(result["rendered"], commands)

    def test_ios_bgp_address_family_inherit_peer_policy_merged(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            vrf="TEST",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    activate=True,
                                    inherit="peer_policy_template",
                                ),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 vrf TEST",
            "neighbor 172.19.10.255 activate",
            "neighbor 172.19.10.255 inherit peer-policy peer_policy_template",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(result["commands"], commands)

    def test_ios_bgp_address_family_inherit_peer_session_merged(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            vrf="TEST",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    activate=True,
                                    inherit_peer_session="peer_session_template",
                                ),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 vrf TEST",
            "neighbor 172.19.10.255 inherit peer-session peer_session_template",
            "neighbor 172.19.10.255 activate",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(result["commands"], commands)

    def test_ios_bgp_address_family_inherit_both_merged(self):
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            vrf="TEST",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    activate=True,
                                    inherit="peer_policy_template",
                                    inherit_peer_session="peer_session_template",
                                ),
                            ],
                        ),
                    ],
                ),
                state="merged",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 vrf TEST",
            "neighbor 172.19.10.255 inherit peer-session peer_session_template",
            "neighbor 172.19.10.255 activate",
            "neighbor 172.19.10.255 inherit peer-policy peer_policy_template",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(result["commands"], commands)

    def test_ios_bgp_address_family_inherit_peer_session_replaced_removed(self):
        """An AF-scoped inherit_peer_session (two leading spaces) must be
        negated under replaced when the desired config omits it."""
        self.execute_show_command.return_value = dedent(
            """\
            router bgp 65000
             bgp log-neighbor-changes
             address-family ipv4 vrf TEST
              neighbor 172.19.10.255 activate
              neighbor 172.19.10.255 inherit peer-session peer_session_template
             exit-address-family
            """,
        )
        set_module_args(
            dict(
                config=dict(
                    as_number="65000",
                    address_family=[
                        dict(
                            afi="ipv4",
                            safi="unicast",
                            vrf="TEST",
                            neighbors=[
                                dict(
                                    neighbor_address="172.19.10.255",
                                    activate=True,
                                ),
                            ],
                        ),
                    ],
                ),
                state="replaced",
            ),
        )
        commands = [
            "router bgp 65000",
            "address-family ipv4 vrf TEST",
            "no neighbor 172.19.10.255 inherit peer-session peer_session_template",
            "exit-address-family",
        ]
        result = self.execute_module(changed=True)
        self.assertEqual(result["commands"], commands)

    NEIGHBOR_RENAME_CONFIG = dedent(
        """\
        router bgp 65000
         address-family ipv4 vrf VRF_A
          neighbor 192.0.2.82 activate
          neighbor 192.0.2.82 prefix-list OLD-PL-IN in
          neighbor 192.0.2.82 route-map OLD-IN in
          neighbor 192.0.2.82 route-map OLD-OUT out
        """,
    )

    def _rename_args(self, state, neighbor):
        neighbor = dict({"neighbor_address": "192.0.2.82", "activate": True}, **neighbor)
        return {
            "config": {
                "as_number": "65000",
                "address_family": [{"afi": "ipv4", "vrf": "VRF_A", "neighbors": [neighbor]}],
            },
            "state": state,
        }

    def test_ios_bgp_address_family_route_map_rename_does_not_remove_the_new_one(self):
        """A neighbor holds one route-map per direction: no neighbor X route-map OLD would remove the NEW one."""
        for state in ("replaced", "overridden"):
            with self.subTest(state=state):
                self.execute_show_command.return_value = self.NEIGHBOR_RENAME_CONFIG
                set_module_args(
                    self._rename_args(
                        state,
                        {
                            "prefix_lists": [{"name": "OLD-PL-IN", "in": True}],
                            "route_maps": [
                                {"name": "NEW-IN", "in": True},
                                {"name": "NEW-OUT", "out": True},
                            ],
                        },
                    ),
                )
                result = self.execute_module(changed=True)
                self.assertEqual(
                    sorted(result["commands"][2:-1]),
                    [
                        "neighbor 192.0.2.82 route-map NEW-IN in",
                        "neighbor 192.0.2.82 route-map NEW-OUT out",
                    ],
                )
                self.assertFalse([c for c in result["commands"] if c.startswith("no ")])

    def test_ios_bgp_address_family_route_map_rename_one_direction_removes_the_other(self):
        self.execute_show_command.return_value = self.NEIGHBOR_RENAME_CONFIG
        set_module_args(
            self._rename_args(
                "replaced",
                {
                    "prefix_lists": [{"name": "OLD-PL-IN", "in": True}],
                    "route_maps": [{"name": "NEW-IN", "in": True}],
                },
            ),
        )
        result = self.execute_module(changed=True)
        self.assertEqual(
            result["commands"][2:-1],
            [
                "neighbor 192.0.2.82 route-map NEW-IN in",
                "no neighbor 192.0.2.82 route-map OLD-OUT out",
            ],
        )

    def test_ios_bgp_address_family_prefix_list_rename_does_not_remove_the_new_one(self):
        self.execute_show_command.return_value = self.NEIGHBOR_RENAME_CONFIG
        set_module_args(
            self._rename_args(
                "replaced",
                {
                    "prefix_lists": [{"name": "NEW-PL-IN", "in": True}],
                    "route_maps": [
                        {"name": "OLD-IN", "in": True},
                        {"name": "OLD-OUT", "out": True},
                    ],
                },
            ),
        )
        result = self.execute_module(changed=True)
        self.assertEqual(
            result["commands"][2:-1],
            ["neighbor 192.0.2.82 prefix-list NEW-PL-IN in"],
        )

    def test_ios_bgp_address_family_route_map_dropped_is_still_removed(self):
        self.execute_show_command.return_value = self.NEIGHBOR_RENAME_CONFIG
        set_module_args(self._rename_args("replaced", {}))
        result = self.execute_module(changed=True)
        self.assertEqual(
            sorted(result["commands"][2:-1]),
            [
                "no neighbor 192.0.2.82 prefix-list OLD-PL-IN in",
                "no neighbor 192.0.2.82 route-map OLD-IN in",
                "no neighbor 192.0.2.82 route-map OLD-OUT out",
            ],
        )

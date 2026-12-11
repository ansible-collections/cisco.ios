#!/usr/bin/python
# -*- coding: utf-8 -*-
# Copyright 2026 Red Hat
# GNU General Public License v3.0+
# (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""
The module file for ios_tunnel_interfaces
"""

from __future__ import absolute_import, division, print_function


__metaclass__ = type

DOCUMENTATION = """
module: ios_tunnel_interfaces
short_description: Resource module to configure tunnel interface parameters.
description:
  - This module configures and manages the tunnel attributes of tunnel interfaces on Cisco IOS.
version_added: 11.8.0
author:
  - Jørgen Spange (@jorgenspange)
notes:
  - Tested against Cisco IOS XE Software, Version 17.12.4 and 17.18.4 on a Catalyst 9300.
  - This module works with connection C(network_cli).
    See U(https://docs.ansible.com/ansible/latest/network/user_guide/platform_ios.html)
  - Managed tunnel modes are C(gre ip), C(gre ipv6) and C(gre multipoint).
  - Tunnel interfaces configured with unmanaged modes (such as C(ipsec ipv4), C(ipsec ipv6),
    C(ipv6ip), C(mpls traffic-eng) or C(vxlan)) are ignored with a warning and are never modified
    or removed by I(state=overridden) or I(state=deleted) without I(config). Explicitly naming an
    unmanaged tunnel interface in I(state=deleted) fails rather than silently succeeding.
options:
  config:
    description:
      - A list of tunnel interface configurations.
      - Interface names must be unique (C(Tu1) and C(Tunnel1) refer to the same interface), and
        string values must be single-line.
    type: list
    elements: dict
    suboptions:
      name:
        description: Unique tunnel interface name, for example C(Tunnel1501) or C(Tu1501).
        type: str
        required: true
      source:
        description: Source of the tunnel, an interface name or an IP address (C(tunnel source)).
        type: str
      destination:
        description: Destination of the tunnel, an IPv4 or IPv6 address (C(tunnel destination)).
        type: str
      mode:
        description:
          - Encapsulation of the tunnel (C(tunnel mode)).
          - C(gre_ip) is the default of IOS and is not printed in the running configuration.
          - C(gre_multipoint) cannot be combined with I(destination).
        type: str
        choices: ["gre_ip", "gre_ipv6", "gre_multipoint"]
      key:
        description: GRE key of the tunnel (C(tunnel key)).
        type: int
      tunnel_vrf:
        description:
          - VRF used to reach the tunnel destination, also called the front-door VRF (C(tunnel vrf)).
          - This is not the VRF of the tunnel interface itself (C(vrf forwarding)), that one is managed by C(ios_vrf_interfaces).
        type: str
      ttl:
        description: TTL of the tunnel packets (C(tunnel ttl)). 255 is the default of IOS and is not printed.
        type: int
      checksum:
        description: Enable GRE checksums (C(tunnel checksum)).
        type: bool
      path_mtu_discovery:
        description: Enable path MTU discovery on the tunnel (C(tunnel path-mtu-discovery)).
        type: bool
  running_config:
    description:
      - This option is used only with state I(parsed).
      - The value of this option should be the output received from the IOS device by
        executing the command B(show running-config | section ^interface Tunnel).
      - The state I(parsed) reads the configuration from C(running_config) option and
        transforms it into Ansible structured data as per the resource module's argspec
        and the value is then returned in the I(parsed) key within the result.
    type: str
  state:
    description:
      - The state the configuration should be left in.
      - With state I(merged), the provided parameters are merged with the existing configuration.
        Existing parameters not specified are preserved; however, switching an existing tunnel to
        C(mode=gre_multipoint) removes its existing C(tunnel destination) (with a warning), because
        IOS refuses C(gre multipoint) while a destination is configured.
      - With state I(replaced), the tunnel interfaces named in the task are replaced with the
        provided configuration. Unspecified tunnel interfaces are left unchanged.
      - With state I(overridden), all managed tunnel interfaces on the device are overridden with
        the provided configuration; tunnel parameters of unspecified interfaces are removed, except
        tunnel interfaces using a mode this module does not manage.
      - With state I(deleted), the tunnel parameters of the interfaces named in the task are
        removed. Without I(config), the parameters of all managed tunnel interfaces are removed
        and unmanaged tunnel interfaces are left unchanged.
      - With state I(gathered), the configuration is read from the device and returned in I(gathered).
      - With state I(rendered), the task configuration is returned as device commands in I(rendered)
        without connecting to the device.
      - With state I(parsed), I(running_config) is returned as structured data in I(parsed).
    type: str
    choices:
      - merged
      - replaced
      - overridden
      - deleted
      - gathered
      - rendered
      - parsed
    default: merged
"""

EXAMPLES = """
# Using merged

# Before state:
# -------------
#
# router#show running-config | section ^interface Tunnel
# router#

- name: Configure the tunnel parameters
  cisco.ios.ios_tunnel_interfaces:
    config:
      - name: Tunnel1501
        source: Loopback499
        destination: 198.51.100.101
        key: 1501
        tunnel_vrf: MGMT
    state: merged

# Task Output
# -----------
#
# commands:
#   - interface Tunnel1501
#   - tunnel source loopback499
#   - tunnel destination 198.51.100.101
#   - tunnel key 1501
#   - tunnel vrf MGMT

# After state:
# ------------
#
# router#show running-config | section ^interface Tunnel
# interface Tunnel1501
#  tunnel source Loopback499
#  tunnel destination 198.51.100.101
#  tunnel key 1501
#  tunnel vrf MGMT

# A complete tunnel interface is built by the modules that own each part

- name: Create the tunnel interface, its description and VRF
  cisco.ios.ios_interfaces:
    config:
      - name: Tunnel1501
        description: "Tunnel to the remote site"
    state: merged

- name: Put the tunnel interface in a VRF
  cisco.ios.ios_vrf_interfaces:
    config:
      - name: Tunnel1501
        vrf_name: CUSTOMER
    state: merged

- name: Address and tune the tunnel interface
  cisco.ios.ios_l3_interfaces:
    config:
      - name: Tunnel1501
        ipv4:
          - address: 192.0.2.82/30
            mtu: 1400
        redirects: false
        tcp_adjust_mss: 1360
        ipv6_redirects: false
        ipv6_unreachables: false
    state: merged

- name: Configure the tunnel parameters
  cisco.ios.ios_tunnel_interfaces:
    config:
      - name: Tunnel1501
        source: Loopback499
        destination: 198.51.100.101
        key: 1501
        tunnel_vrf: MGMT
    state: merged

# router#show running-config interface Tunnel1501
# interface Tunnel1501
#  description Tunnel to the remote site
#  vrf forwarding CUSTOMER
#  ip address 192.0.2.82 255.255.255.252
#  no ip redirects
#  ip mtu 1400
#  ip tcp adjust-mss 1360
#  no ipv6 redirects
#  no ipv6 unreachables
#  tunnel source Loopback499
#  tunnel destination 198.51.100.101
#  tunnel key 1501
#  tunnel vrf MGMT

# Using replaced

# Before state:
# -------------
#
# interface Tunnel1501
#  tunnel source Loopback499
#  tunnel destination 198.51.100.101
#  tunnel key 1501
#  tunnel vrf MGMT

- name: Replace the tunnel parameters
  cisco.ios.ios_tunnel_interfaces:
    config:
      - name: Tunnel1501
        source: Loopback499
        destination: 198.51.100.102
        ttl: 64
    state: replaced

# Task Output
# -----------
#
# commands:
#   - interface Tunnel1501
#   - tunnel destination 198.51.100.102
#   - no tunnel key
#   - no tunnel vrf MGMT
#   - tunnel ttl 64

# Using overridden

# Before state:
# -------------
#
# interface Tunnel1501
#  tunnel source Loopback499
#  tunnel destination 198.51.100.101
# interface Tunnel1502
#  tunnel source Loopback499
#  tunnel destination 198.51.100.102

- name: Override the tunnel parameters
  cisco.ios.ios_tunnel_interfaces:
    config:
      - name: Tunnel1501
        source: Loopback499
        destination: 198.51.100.101
    state: overridden

# Task Output
# -----------
#
# commands:
#   - interface Tunnel1502
#   - no tunnel source
#   - no tunnel destination

# Using deleted

- name: Remove the tunnel parameters of one interface
  cisco.ios.ios_tunnel_interfaces:
    config:
      - name: Tunnel1501
    state: deleted

- name: Remove the tunnel parameters of all tunnel interfaces
  cisco.ios.ios_tunnel_interfaces:
    state: deleted

# Using gathered

- name: Gather the tunnel parameters
  cisco.ios.ios_tunnel_interfaces:
    state: gathered

# Task Output
# -----------
#
# gathered:
#   - name: Tunnel1501
#     source: Loopback499
#     destination: 198.51.100.101
#     key: 1501
#     tunnel_vrf: MGMT

# Using rendered

- name: Render the tunnel commands
  cisco.ios.ios_tunnel_interfaces:
    config:
      - name: Tunnel1502
        mode: gre_multipoint
        source: Loopback499
        key: 7
    state: rendered

# Task Output
# -----------
#
# rendered:
#   - interface Tunnel1502
#   - tunnel mode gre multipoint
#   - tunnel source loopback499
#   - tunnel key 7

# Using parsed

- name: Parse the tunnel parameters
  cisco.ios.ios_tunnel_interfaces:
    running_config: |
      interface Tunnel1501
       tunnel source Loopback499
       tunnel destination 198.51.100.101
       tunnel key 1501
    state: parsed

# Task Output
# -----------
#
# parsed:
#   - name: Tunnel1501
#     source: Loopback499
#     destination: 198.51.100.101
#     key: 1501
"""

RETURN = """
before:
  description: The configuration prior to the module invocation.
  returned: when I(state) is C(merged), C(replaced), C(overridden) or C(deleted)
  type: list
  sample: >
    This output will always be in the same format as the
    module argspec.
after:
  description: The resulting configuration after module execution.
  returned: when changed
  type: list
  sample: >
    This output will always be in the same format as the
    module argspec.
commands:
  description: The set of commands pushed to the remote device.
  returned: when I(state) is C(merged), C(replaced), C(overridden) or C(deleted)
  type: list
  sample:
    - interface Tunnel1501
    - tunnel source loopback499
    - tunnel destination 198.51.100.101
rendered:
  description: The provided configuration in the task rendered in device native format (offline).
  returned: when I(state) is C(rendered)
  type: list
  sample:
    - interface Tunnel1501
    - tunnel source loopback499
gathered:
  description: Facts about the network resource gathered from the remote device as structured data.
  returned: when I(state) is C(gathered)
  type: list
  sample: >
    This output will always be in the same format as the
    module argspec.
parsed:
  description: The device native config provided in I(running_config) option parsed into structured data as per module argspec.
  returned: when I(state) is C(parsed)
  type: list
  sample: >
    This output will always be in the same format as the
    module argspec.
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.ansible.netcommon.plugins.module_utils.network.common.utils import (
    emit_warnings,
)

from ansible_collections.cisco.ios.plugins.module_utils.network.ios.argspec.tunnel_interfaces.tunnel_interfaces import (
    TunnelInterfacesArgs,
)
from ansible_collections.cisco.ios.plugins.module_utils.network.ios.config.tunnel_interfaces.tunnel_interfaces import (
    TunnelInterfaces,
)


def main():
    """
    Main entry point for module execution

    :returns: the result form module invocation
    """
    module = AnsibleModule(
        argument_spec=TunnelInterfacesArgs.argument_spec,
        mutually_exclusive=[["config", "running_config"]],
        required_if=[
            ["state", "merged", ["config"]],
            ["state", "replaced", ["config"]],
            ["state", "overridden", ["config"]],
            ["state", "rendered", ["config"]],
            ["state", "parsed", ["running_config"]],
        ],
        supports_check_mode=True,
    )

    result = TunnelInterfaces(module).execute_module()
    emit_warnings(module, result)
    module.exit_json(**result)


if __name__ == "__main__":
    main()

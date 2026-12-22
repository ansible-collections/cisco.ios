.. _cisco.ios.ios_interfaces_module:


************************
cisco.ios.ios_interfaces
************************

**Resource module to configure interfaces.**


Version added: 1.0.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------
- This module manages the interface attributes of Cisco IOS network devices.




Parameters
----------

.. raw:: html

    <table  border=0 cellpadding=0 class="documentation-table">
        <tr>
            <th colspan="5">Parameter</th>
            <th>Choices/<font color="blue">Defaults</font></th>
            <th width="100%">Comments</th>
        </tr>
            <tr>
                <td colspan="5">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>config</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">list</span>
                         / <span style="color: purple">elements=dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>A dictionary of interface options</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>description</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Interface description.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>duplex</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>full</li>
                                    <li>half</li>
                                    <li>auto</li>
                        </ul>
                </td>
                <td>
                        <div>Interface link status. Applicable for Ethernet interfaces only, either in half duplex, full duplex or in automatic state which negotiates the duplex automatically.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>enable</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Configure the interface <code>enable</code> / <code>no enable</code> speed-mode command on dual-mode or shared port-group interfaces.</div>
                        <div>Used on Catalyst 9000 platforms to activate a higher-speed interface in a shared port group, such as <code>HundredGigE</code> 100G mode on Catalyst 9600 (C9600-LC-24C), Catalyst 9500 High Performance, and Catalyst 9400 (Supervisor 2/2XL), or <code>TwentyFiveGigE</code> / <code>FortyGigabitEthernet</code> uplinks on Catalyst 9400 (Supervisor 1XL-Y).</div>
                        <div>Set the value to <code>true</code> to enter <code>enable</code> or to <code>false</code> to enter <code>no enable</code>.</div>
                        <div><code>no enable</code> changes the port speed mode and can flap the link.</div>
                        <div>With <em>state=replaced</em>, <em>state=overridden</em> and <em>state=deleted</em> an interface that has <code>enable</code> configured and does not set this option gets <code>no enable</code>, like any other option.</div>
                        <div>IOS only accepts this command on ports that support speed-mode switching; setting it on an unsupported interface fails on apply.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>enabled</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Administrative state of the interface.</div>
                        <div>Set the value to <code>true</code> to administratively enable the interface or <code>false</code> to disable it.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>logging</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Logging interface events</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>bundle_status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>BUNDLE/UNBUNDLE messages</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>link_status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>UPDOWN and CHANGE messages</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>nfas_status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>NFAS D-channel status messages</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>spanning_tree</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Spanning-tree Interface events</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Spanning-tree state change messages</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>subif_link_status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Sub-interface UPDOWN and CHANGE messages</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>trunk_status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>TRUNK status messages</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>mac_address</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>H.H.H  MAC address.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>mode</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>layer2</li>
                                    <li>layer3</li>
                        </ul>
                </td>
                <td>
                        <div>Manage Layer2 or Layer3 state of the interface.</div>
                        <div>For a Layer 2 appliance mode Layer2 adds switchport command ( default impacts idempotency).</div>
                        <div>For a Layer 2 appliance mode Layer3 adds no switchport command.</div>
                        <div>For a Layer 3 appliance mode Layer3/2 has no impact rather command fails on apply.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>mtu</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">integer</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>MTU for a specific interface. Applicable for Ethernet interfaces only.</div>
                        <div>Refer to vendor documentation for valid values.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>name</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                         / <span style="color: red">required</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Full name of interface, e.g. GigabitEthernet0/2, loopback999.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>service_policy</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Service policy configuration</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>input</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the input of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>output</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the output of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>type_options</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Configure CPL Service Policy</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>access_control</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>access-control specific policy-map</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>input</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the input of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>output</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the output of an interface</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>epbr</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Configure ePBR Service Policy</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>input</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the input of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>output</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the output of an interface</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>nwpi</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Configure Network Wide Path Insight Service Policy</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>input</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the input of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>output</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the output of an interface</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>packet_service</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Configure Packet-Service Service Policy</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>input</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the input of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>output</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the output of an interface</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>service_chain</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Configure Service-chain Service Policy</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>input</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the input of an interface</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>output</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Assign policy-map to the output of an interface</div>
                </td>
            </tr>



            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>snmp</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>snmp trap configurations</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>ifindex</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Persist ifindex for the interface</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>clear</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Clear Enable/Disable ifIndex persistence</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>persist</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Enable/Disable ifIndex persistence</div>
                </td>
            </tr>

            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="3">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>trap</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Allow a specific SNMP trap</div>
                </td>
            </tr>
                                <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>ip</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>internet protocol (snmp trap ip verify drop-rate)</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>link_status</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>Allow SNMP LINKUP and LINKDOWN traps (snmp trap link-status permit duplicates)</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>mac_notification_added</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>MAC Address notification for the interface (snmp trap mac-notification change added)</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                    <td class="elbow-placeholder"></td>
                <td colspan="2">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>mac_notification_removed</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">boolean</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li>no</li>
                                    <li>yes</li>
                        </ul>
                </td>
                <td>
                        <div>MAC Address notification for the interface (snmp trap mac-notification change removed)</div>
                </td>
            </tr>


            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>speed</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>Interface link speed. Applicable for Ethernet interfaces only.</div>
                </td>
            </tr>
            <tr>
                    <td class="elbow-placeholder"></td>
                <td colspan="4">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>template</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>IOS template name.</div>
                </td>
            </tr>

            <tr>
                <td colspan="5">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>running_config</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                </td>
                <td>
                        <div>This option is used only with state <em>parsed</em>.</div>
                        <div>The value of this option should be the output received from the IOS device by executing the command <b>show running-config | section ^interface</b>.</div>
                        <div>The state <em>parsed</em> reads the configuration from <code>running_config</code> option and transforms it into Ansible structured data as per the resource module&#x27;s argspec and the value is then returned in the <em>parsed</em> key within the result.</div>
                </td>
            </tr>
            <tr>
                <td colspan="5">
                    <div class="ansibleOptionAnchor" id="parameter-"></div>
                    <b>state</b>
                    <a class="ansibleOptionLink" href="#parameter-" title="Permalink to this option"></a>
                    <div style="font-size: small">
                        <span style="color: purple">string</span>
                    </div>
                </td>
                <td>
                        <ul style="margin: 0; padding: 0"><b>Choices:</b>
                                    <li><div style="color: blue"><b>merged</b>&nbsp;&larr;</div></li>
                                    <li>replaced</li>
                                    <li>overridden</li>
                                    <li>deleted</li>
                                    <li>rendered</li>
                                    <li>gathered</li>
                                    <li>purged</li>
                                    <li>parsed</li>
                        </ul>
                </td>
                <td>
                        <div>The state the configuration should be left in</div>
                        <div>The states <em>rendered</em>, <em>gathered</em> and <em>parsed</em> does not perform any change on the device.</div>
                        <div>The state <em>rendered</em> will transform the configuration in <code>config</code> option to platform specific CLI commands which will be returned in the <em>rendered</em> key within the result. For state <em>rendered</em> active connection to remote host is not required.</div>
                        <div>The state <em>gathered</em> will fetch the running configuration from device and transform it into structured data in the format as per the resource module argspec and the value is returned in the <em>gathered</em> key within the result.</div>
                        <div>The state <em>parsed</em> reads the configuration from <code>running_config</code> option and transforms it into JSON format as per the resource module parameters and the value is returned in the <em>parsed</em> key within the result. The value of <code>running_config</code> option should be the same format as the output of command <em>show running-config | include ip route|ipv6 route</em> executed on device. For state <em>parsed</em> active connection to remote host is not required.</div>
                        <div>The state <em>purged</em> negates virtual/logical interfaces that are specified in task from running-config.</div>
                </td>
            </tr>
    </table>
    <br/>


Notes
-----

.. note::
   - Tested against Cisco IOSXE Version 17.3 on CML.
   - This module works with connection ``network_cli``. See https://docs.ansible.com/ansible/latest/network/user_guide/platform_ios.html
   - The module examples uses callback plugin (stdout_callback = yaml) to generate task output in yaml format.



Examples
--------

.. code-block:: yaml

    # Using merged

    # Before state:
    # -------------
    #
    # Router#sh running-config | section interface
    # interface Loopback888
    #  no ip address
    # interface Loopback999
    #  no ip address
    # interface GigabitEthernet1
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  description Configured and Merged by Ansible Network
    #  ip address dhcp
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  no ip address
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto

    - name: Merge provided configuration with device configuration
      cisco.ios.ios_interfaces:
        config:
          - name: GigabitEthernet2
            description: Configured and Merged by Ansible Network
            enabled: true
          - name: GigabitEthernet3
            description: Configured and Merged by Ansible Network
            mtu: 3800
            enabled: false
            speed: 100
            duplex: full
        state: merged

    # Task Output
    # -----------
    #
    # before:
    # - enabled: true
    #   name: GigabitEthernet1
    # - description: Configured and Merged by Ansible Network
    #   enabled: true
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Merged by Ansible Network
    #   enabled: false
    #   mtu: 3800
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: true
    #   name: Loopback888
    # - enabled: true
    #   name: Loopback999
    # commands:
    # - interface GigabitEthernet3
    # - description Configured and Merged by Ansible Network
    # - speed 100
    # - mtu 3800
    # - duplex full
    # - shutdown
    # after:
    # - enabled: true
    #   name: GigabitEthernet1
    # - description: Configured and Merged by Ansible Network
    #   enabled: true
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Merged by Ansible Network
    #   enabled: true
    #   mtu: 2800
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: true
    #   name: Loopback888
    # - enabled: true
    #   name: Loopback999

    # After state:
    # ------------
    #
    # Router#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    # interface Loopback999
    #  no ip address
    # interface GigabitEthernet1
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  description Configured and Merged by Ansible Network
    #  ip address dhcp
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Merged by Ansible Network
    #  mtu 3800
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto

    # Using merged - with mode attribute

    # Before state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface GigabitEthernet1
    #  description Configured by Ansible
    # interface GigabitEthernet2
    #  description This is test
    # interface GigabitEthernet3
    #  description This is test
    #  no switchport

    - name: Merge provided configuration with device configuration
      cisco.ios.ios_interfaces:
        config:
          - name: GigabitEthernet2
            description: Configured and Merged by Ansible Network
            enabled: true
            mode: layer2
          - name: GigabitEthernet3
            description: Configured and Merged by Ansible Network
            mode: layer3
        state: merged

    # Task Output
    # -----------
    #
    # before:
    # - enabled: true
    #   name: GigabitEthernet1
    # - description: Configured and Merged by Ansible Network
    #   name: GigabitEthernet2
    # - description: Configured and Merged by Ansible Network
    #   name: GigabitEthernet3
    # commands:
    # - interface GigabitEthernet2
    # - description Configured and Merged by Ansible Network
    # - switchport
    # - interface GigabitEthernet3
    # - description Configured and Merged by Ansible Network
    # after:
    # - enabled: true
    #   name: GigabitEthernet1
    # - description: Configured and Merged by Ansible Network
    #   enabled: true
    #   name: GigabitEthernet2
    # - description: Configured and Merged by Ansible Network
    #   name: GigabitEthernet3
    #   mode: layer3

    # After state:
    # ------------
    #
    # vios#show running-config | section ^interface
    # interface GigabitEthernet1
    #  description Configured by Ansible
    # interface GigabitEthernet2
    #  description Configured and Merged by Ansible Network
    # interface GigabitEthernet3
    #  description Configured and Merged by Ansible Network
    #  no switchport

    # Using merged - with enable (100G mode on a Catalyst 9600 C9600-LC-24C)

    # Before state:
    # -------------
    #
    # Cat9600#show running-config | section ^interface HundredGigE
    # interface HundredGigE1/0/25
    #  description 100G uplink
    #  enable
    # interface HundredGigE1/0/27
    #  description Not in 100G mode yet

    - name: Run the port 27 in 100G mode, the port 25 already is
      cisco.ios.ios_interfaces:
        config:
          - name: HundredGigE1/0/25
            enable: true
          - name: HundredGigE1/0/27
            enable: true
        state: merged

    # Task Output
    # -----------
    #
    # commands:
    # - interface HundredGigE1/0/27
    # - enable

    # After state:
    # ------------
    #
    # Cat9600#show running-config | section ^interface HundredGigE
    # interface HundredGigE1/0/25
    #  description 100G uplink
    #  enable
    # interface HundredGigE1/0/27
    #  description Not in 100G mode yet
    #  enable

    # Using replaced

    # Before state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    # interface Loopback999
    #  no ip address
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  no ip address
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname

    - name: Replaces device configuration of listed interfaces with provided configuration
      cisco.ios.ios_interfaces:
        config:
          - name: GigabitEthernet3
            description: Configured and Replaced by Ansible Network
            enabled: false
            speed: 1000
        state: replaced

    # Task Output
    # -----------
    #
    # before:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: true
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - enabled: true
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: true
    #   name: Loopback888
    # - enabled: true
    #   name: Loopback999
    # - enabled: true
    #   name: Vlan50
    # commands:
    # - interface GigabitEthernet3
    # - description Configured and Replaced by Ansible Network
    # - shutdown
    # after:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: true
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Replaced by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: true
    #   name: Loopback888
    # - enabled: true
    #   name: Loopback999
    # - enabled: true
    #   name: Vlan50

    # After state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    # interface Loopback999
    #  no ip address
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Replaced by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname

    # Using overridden

    # Before state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    # interface Loopback999
    #  no ip address
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Replaced by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname

    - name: Override device configuration of all interfaces with provided configuration
      cisco.ios.ios_interfaces:
        config:
          - description: Management interface do not change
            enabled: true
            name: GigabitEthernet1
          - name: GigabitEthernet2
            description: Configured and Overridden by Ansible Network
            speed: 10000
          - name: GigabitEthernet3
            description: Configured and Overridden by Ansible Network
            enabled: false
        state: overridden

    # Task Output
    # -----------
    #
    # before:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: true
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Replaced by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: true
    #   name: Loopback888
    # - enabled: true
    #   name: Loopback999
    # - enabled: true
    #   name: Vlan50
    # commands:
    # - interface loopback888
    # - shutdown
    # - interface loopback999
    # - shutdown
    # - interface Vlan50
    # - shutdown
    # - interface GigabitEthernet2
    # - description Configured and Overridden by Ansible Network
    # - speed 10000
    # - interface GigabitEthernet3
    # - description Configured and Overridden by Ansible Network
    # - no speed 1000
    # after:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - description: Configured and Overridden by Ansible Network
    #   enabled: true
    #   name: GigabitEthernet2
    #   speed: '10000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback888
    # - enabled: false
    #   name: Loopback999
    # - enabled: false
    #   name: Vlan50

    # After state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    #  shutdown
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  description Configured and Overridden by Ansible Network
    #  ip address dhcp
    #  speed 10000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname
    #  shutdown

    # Using Deleted

    # Before state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    #  shutdown
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  description Configured and Overridden by Ansible Network
    #  ip address dhcp
    #  speed 10000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname
    #  shutdown

    - name: "Delete interface attributes (Note: This won't delete the interface itself)"
      cisco.ios.ios_interfaces:
        config:
          - name: GigabitEthernet2
        state: deleted

    # Task Output
    # -----------
    #
    # before:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - description: Configured and Overridden by Ansible Network
    #   enabled: true
    #   name: GigabitEthernet2
    #   speed: '10000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback888
    # - enabled: false
    #   name: Loopback999
    # - enabled: false
    #   name: Vlan50
    # commands:
    # - interface GigabitEthernet2
    # - no description Configured and Overridden by Ansible Network
    # - no speed 10000
    # - shutdown
    # after:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: false
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback888
    # - enabled: false
    #   name: Loopback999
    # - enabled: false
    #   name: Vlan50

    # After state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    #  shutdown
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname
    #  shutdown

    # Using Purged

    # Before state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback888
    #  no ip address
    #  shutdown
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto
    # interface Vlan50
    #  ip address dhcp hostname testHostname
    #  shutdown

    - name: "Purge given interfaces (Note: This will delete the interface itself)"
      cisco.ios.ios_interfaces:
        config:
          - name: Loopback888
          - name: Vlan50
        state: purged

    # Task Output
    # -----------
    #
    # before:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: false
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback888
    # - enabled: false
    #   name: Loopback999
    # - enabled: false
    #   name: Vlan50
    # commands:
    # - no interface loopback888
    # - no interface Vlan50
    # after:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: false
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback999

    # After state:
    # -------------
    #
    # vios#show running-config | section ^interface
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto

    # Using gathered

    # Before state:
    # -------------
    #
    # vios#sh running-config | section ^interface
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto

    - name: Gather facts of interfaces
      cisco.ios.ios_interfaces:
        config:
        state: gathered

    # Task Output
    # -----------
    #
    # gathered:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: false
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback999

    # Using rendered

    - name: Render the commands for provided configuration
      cisco.ios.ios_interfaces:
        config:
          - name: GigabitEthernet1
            description: Configured by Ansible-Network
            mtu: 110
            enabled: true
            duplex: half
          - name: GigabitEthernet2
            description: Configured by Ansible-Network
            mtu: 2800
            enabled: false
            speed: 100
            duplex: full
        state: rendered

    # Task Output
    # -----------
    #
    # rendered:
    # - interface GigabitEthernet1
    # - description Configured by Ansible-Network
    # - mtu 110
    # - duplex half
    # - no shutdown
    # - interface GigabitEthernet2
    # - description Configured by Ansible-Network
    # - speed 100
    # - mtu 2800
    # - duplex full
    # - shutdown

    # Using parsed

    # File: parsed.cfg
    # ----------------
    #
    # interface Loopback999
    #  no ip address
    #  shutdown
    # interface GigabitEthernet1
    #  description Management interface do not change
    #  ip address dhcp
    #  negotiation auto
    # interface GigabitEthernet2
    #  ip address dhcp
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet3
    #  description Configured and Overridden by Ansible Network
    #  no ip address
    #  shutdown
    #  speed 1000
    #  no negotiation auto
    # interface GigabitEthernet4
    #  no ip address
    #  shutdown
    #  negotiation auto

    - name: Parse the provided configuration
      cisco.ios.ios_interfaces:
        running_config: "{{ lookup('file', 'parsed.cfg') }}"
        state: parsed

    # Task Output
    # -----------
    #
    # parsed:
    # - description: Management interface do not change
    #   enabled: true
    #   name: GigabitEthernet1
    # - enabled: false
    #   name: GigabitEthernet2
    #   speed: '1000'
    # - description: Configured and Overridden by Ansible Network
    #   enabled: false
    #   name: GigabitEthernet3
    #   speed: '1000'
    # - enabled: false
    #   name: GigabitEthernet4
    # - enabled: false
    #   name: Loopback999



Return Values
-------------
Common return values are documented `here <https://docs.ansible.com/ansible/latest/reference_appendices/common_return_values.html#common-return-values>`_, the following are the fields unique to this module:

.. raw:: html

    <table border=0 cellpadding=0 class="documentation-table">
        <tr>
            <th colspan="1">Key</th>
            <th>Returned</th>
            <th width="100%">Description</th>
        </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-"></div>
                    <b>after</b>
                    <a class="ansibleOptionLink" href="#return-" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>when changed</td>
                <td>
                            <div>The resulting configuration after module execution.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">This output will always be in the same format as the module argspec.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-"></div>
                    <b>before</b>
                    <a class="ansibleOptionLink" href="#return-" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">dictionary</span>
                    </div>
                </td>
                <td>when <em>state</em> is <code>merged</code>, <code>replaced</code>, <code>overridden</code>, <code>deleted</code> or <code>purged</code></td>
                <td>
                            <div>The configuration prior to the module execution.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">This output will always be in the same format as the module argspec.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-"></div>
                    <b>commands</b>
                    <a class="ansibleOptionLink" href="#return-" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                    </div>
                </td>
                <td>when <em>state</em> is <code>merged</code>, <code>replaced</code>, <code>overridden</code>, <code>deleted</code> or <code>purged</code></td>
                <td>
                            <div>The set of commands pushed to the remote device.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">[&#x27;interface GigabitEthernet2&#x27;, &#x27;speed 1200&#x27;, &#x27;mtu 1800&#x27;]</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-"></div>
                    <b>gathered</b>
                    <a class="ansibleOptionLink" href="#return-" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                    </div>
                </td>
                <td>when <em>state</em> is <code>gathered</code></td>
                <td>
                            <div>Facts about the network resource gathered from the remote device as structured data.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">This output will always be in the same format as the module argspec.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-"></div>
                    <b>parsed</b>
                    <a class="ansibleOptionLink" href="#return-" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                    </div>
                </td>
                <td>when <em>state</em> is <code>parsed</code></td>
                <td>
                            <div>The device native config provided in <em>running_config</em> option parsed into structured data as per module argspec.</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">This output will always be in the same format as the module argspec.</div>
                </td>
            </tr>
            <tr>
                <td colspan="1">
                    <div class="ansibleOptionAnchor" id="return-"></div>
                    <b>rendered</b>
                    <a class="ansibleOptionLink" href="#return-" title="Permalink to this return value"></a>
                    <div style="font-size: small">
                      <span style="color: purple">list</span>
                    </div>
                </td>
                <td>when <em>state</em> is <code>rendered</code></td>
                <td>
                            <div>The provided configuration in the task rendered in device-native format (offline).</div>
                    <br/>
                        <div style="font-size: smaller"><b>Sample:</b></div>
                        <div style="font-size: smaller; color: blue; word-wrap: break-word; word-break: break-all;">[&#x27;interface GigabitEthernet1&#x27;, &#x27;description Interface description&#x27;, &#x27;shutdown&#x27;]</div>
                </td>
            </tr>
    </table>
    <br/><br/>


Status
------


Authors
~~~~~~~

- Sumit Jaiswal (@justjais)
- Sagar Paul (@KB-perByte)

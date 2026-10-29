/*
Copyright 2023.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
*/

package v2

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"k8s.io/apimachinery/pkg/runtime/schema"
)

var KRouterGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "Router"}

// The Router enables the configuration and management of routing functions within a network. This resource allows for setting a unique Router ID, configuring VNIs and EVIs with options for automatic allocation, and defining import and export route targets. It also includes advanced configuration options such as BGP settings, including autonomous system numbers, AFI/SAFI options, and route advertisement preferences. Node selectors can be used to constrain the deployment of the router to specific nodes within the network.
// +kubebuilder:storageversion
type RouterSpec struct {
	// The name of the Router to configure on the device.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Configured Name"
	// +eda:ui:visibleif=false
	ConfiguredName string `json:"configuredName,omitempty"`
	// Select the type of Router. Simple doesn't include any overlay control plane or dataplane properties (such as EVPN/VXLAN). EVPNVXLAN includes the properties needed to provision this Router over an IP Fabric.
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=2000
	// +eda:ui:title="Type"
	// +kubebuilder:validation:Enum=Simple;EVPNVXLAN;EVPNMPLS;IPVPN
	// +kubebuilder:validation:Optional
	// +kubebuilder:default="EVPNVXLAN"
	Type string `json:"type,omitempty"`
	// Encapsulation-specific options (such as MPLS tunneling options).
	// +eda:ui:title="Encapsulation Options"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	// +kubebuilder:default={"vxlan":{"vniPool":"vni-pool", "tunnelIndexPool":"tunnel-index-pool"}}
	EncapOptions *RouterEncapOptions `json:"encapOptions,omitempty"`
	// The description of the Router.
	// +eda:ui:title="Description"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=1000
	// +eda:ui:singlelinegroup="Description"
	// +kubebuilder:validation:Optional
	Description string `json:"description,omitempty"`
	// Router ID.
	// +kubebuilder:validation:Optional
	// +eda:ui:category="RouterSpec"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=4000
	// +eda:ui:title="Router ID"
	RouterID string `json:"routerID,omitempty"`
	// EVI for the Router; leave blank for auto-allocation from EVI pool. Optional for IPVPN (can be used to auto-derive RTs), required for EVPN.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=65535
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="EVI"
	// +eda:ui:title="EVI"
	// +eda:ui:orderpriority=6000
	EVI int32 `json:"evi,omitempty"`
	// Reference to EVI pool for auto-allocation.
	// +kubebuilder:default="evi-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="EVI"
	// +eda:ui:title="EVI Allocation Pool"
	// +eda:ui:orderpriority=6000
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	EVIPool string `json:"eviPool,omitempty"`
	// Import route target in 'target:N:N' format, if not specified, the default value taken as "target:1:<evi>".
	// +kubebuilder:validation:Pattern=^target.*$
	// +eda:ui:columnspan=2
	// +eda:ui:category="ImportExport"
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:orderpriority=7000
	// +eda:ui:title="Import Target"
	ImportTarget string `json:"importTarget,omitempty"`
	// Export route target in 'target:N:N' format, if not specified, the default value taken as "target:1:<evi>".
	// +kubebuilder:validation:Pattern=^target.*$
	// +eda:ui:columnspan=2
	// +eda:ui:category="ImportExport"
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:orderpriority=7000
	// +eda:ui:title="Export Target"
	ExportTarget string `json:"exportTarget,omitempty"`
	// BGP configuration.
	// +eda:ui:title="BGP Configuration"
	// +eda:ui:orderpriority=9000
	BGP *BGP `json:"bgp,omitempty"`
	// Route leaking controlled by routing policies in and out of the DefaultRouter.
	// +eda:ui:title="Route Leaking"
	// +eda:ui:orderpriority=10000
	// +eda:ui:columnspan=4
	RouteLeaking *RouteLeaking `json:"routeLeaking,omitempty"`
	// Resilient Hashing configuration.
	// +eda:ui:title="Resilient Hashing"
	// +eda:ui:orderpriority=14000
	// +eda:ui:columnspan=2
	ResilientHashing *ResilientHashing `json:"resilientHashing,omitempty"`
	// Node selectors for deployment constraints.  If Nodes are selected, the Router will only be deployed on the Nodes selected, if left blank it will be deployed on all Nodes for which there are IRB or RoutedInterfaces referencing this Router.
	// +eda:ui:title="Node Selector"
	// +eda:ui:columnspan=2
	// +eda:ui:format="labelselector"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"core.eda.nokia.com","kind":"TopoNode"}`
	// +eda:ui:orderpriority=7500
	// +listType=set
	NodeSelectors []string `json:"nodeSelectors,omitempty"`
	// Set the maximum number of ECMP paths for the Router. This is supported only by some platforms, and will be ignored for others.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=256
	// +eda:ui:title="Maximum ECMP Paths"
	// +eda:ui:orderpriority=12000
	// +eda:ui:columnspan=2
	// +eda:ui:advanced=true
	ECMP int32 `json:"ecmp,omitempty"`
	// Dynamic load balancing configuration.
	// +eda:ui:title="Dynamic Load Balancing"
	// +eda:ui:orderpriority=15000
	DynamicLoadBalancing *DynamicLoadBalancing `json:"dynamicLoadBalancing,omitempty"`
	// Additional (advanced) traffic processing options that are specific to some platforms.
	// +eda:ui:title="Traffic Forwarding"
	// +eda:ui:orderpriority=16000
	// +eda:ui:columnspan=2
	// +eda:ui:advanced=true
	ForwardingOptions *ForwardingOptions `json:"forwardingOptions,omitempty"`
}

type ForwardingOptions struct {
	// Check if IPv4 address family is enabled on receiving interface for IPv4 traffic. If false, traffic will be accepted from any interface regardless of address family configuration. Applicable only to SR Linux, ignored for unsupported platforms.
	// +optional
	// +eda:ui:title="IPv4 Rx Check"
	// +eda:ui:summary="Check if IPv4 address family is enabled on receiving interface for IPv4 traffic."
	// +eda:ui:description="This option enables a check on the receiving interface for incoming IPv4 traffic.\n\n If set to true, the router will verify that the interface has the IPv4 address family enabled before accepting the traffic.\n\n If set to false, the router will accept IPv4 traffic from any interface regardless of its address family configuration.\n\nThis option is applicable only to SR Linux and will be ignored on unsupported platforms."
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="RxChecks"
	// +kubebuilder:default=false
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	IPv4RxCheck *bool `json:"ipv4RxCheck,omitempty"`
	// Check if IPv6 address family is enabled on receiving interface for IPv6 traffic. If false, traffic will be accepted from any interface regardless of address family configuration. Applicable only to SR Linux, ignored for unsupported platforms.
	// +optional
	// +eda:ui:title="IPv6 Rx Check"
	// +eda:ui:summary="Check if IPv6 address family is enabled on receiving interface for IPv6 traffic."
	// +eda:ui:description="This option enables a check on the receiving interface for incoming IPv6 traffic.\n\n If set to true, the router will verify that the interface has the IPv6 address family enabled before accepting the traffic.\n\n If set to false, the router will accept IPv6 traffic from any interface regardless of its address family configuration.\n\nThis option is applicable only to SR Linux and will be ignored on unsupported platforms."
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="RxChecks"
	// +kubebuilder:default=false
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	IPv6RxCheck *bool `json:"ipv6RxCheck,omitempty"`
}

type RouterEncapOptions struct {
	// VXLAN encapsulation options. Only applicable if VXLAN encapsulation is used (Type=EVPNVXLAN).
	// +eda:ui:title="VXLAN Options"
	// +eda:ui:orderpriority=2000
	// +kubebuilder:validation:Optional
	VXLAN *RouterVXLANOptions `json:"vxlan,omitempty"`
	// MPLS encapsulation optionss. Only applicable if MPLS encapsulation is used (Type=EVPNMPLS or Type=IPVPN).
	// +eda:ui:title="MPLS Options"
	// +eda:ui:orderpriority=5000
	// +kubebuilder:validation:Optional
	MPLS *RouterMPLSOptions `json:"mpls,omitempty"`
}

type RouterVXLANOptions struct {
	// VNI for the Router; leave blank for auto-allocation from VNI pool. Only applicable to VXLAN encapsulation.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=16777215
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="VNI"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=5000
	// +eda:ui:title="VNI"
	VNI int32 `json:"vni,omitempty"`
	// Reference to VNI pool for auto-allocation. Only applicable to VXLAN encapsulation.
	// +kubebuilder:default="vni-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="VNI"
	// +eda:ui:orderpriority=5000
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	// +eda:ui:title="VNI Allocation Pool"
	VNIPool string `json:"vniPool,omitempty"`
	// Reference to tunnel index allocation pool.
	// +kubebuilder:default="tunnel-index-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:orderpriority=8000
	// +eda:ui:title="Tunnel Index Pool"
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	TunnelIndexPool string `json:"tunnelIndexPool,omitempty"`
}

type RouterMPLSOptions struct {
	// Allowed tunnel types for MPLS transport.
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=5000
	// +eda:ui:title="Allowed Tunnel Types"
	// +listType=set
	AllowedTunnelTypes []TunnelType `json:"allowedTunnelTypes,omitempty"`
}

type ResilientHashing struct {
	// IPv4 or IPv6 prefix. Active routes in the FIB that exactly match this prefix or that are longer matches of this prefix are provided with resilient-hash programming.
	// +eda:ui:title="Prefix"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	// +eda:ui:format="ip"
	// +listType=map
	// +listMapKey=prefix
	Prefixes []*ResilientHashPrefix `json:"prefixes,omitempty"`
}

type DynamicLoadBalancing struct {
	// List of IPv4 and/or IPv6 prefixes. Active routes in the FIB that are covered by this list are programmed with dynamic load balancing if conditions are met.
	// +eda:ui:title="Prefixes"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:MinItems=1
	// +listType=set
	Prefixes []*IPPrefix `json:"prefixes,omitempty"`
}

type IPPrefix string

type ResilientHashPrefix struct {
	// IPv4 or IPv6 prefix. Active routes in the FIB that exactly match this prefix or that are longer matches of this prefix are provided with resilient-hash programming.
	// +eda:ui:title="Prefix"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	// +eda:ui:format="ip"
	// +kubebuilder:validation:Required
	Prefix string `json:"prefix"`

	// The number of times each next-hop is repeated in the fill pattern if there are max-paths ECMP next-hops.
	// +eda:ui:title="Max Paths"
	// +eda:ui:orderpriority=600
	// +eda:ui:columnspan=2
	// +eda:ui:format="number"
	// +kubebuilder:validation:Required
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=32
	// +kubebuilder:default=1
	HashBucketsPerPath int32 `json:"hashBucketsPerPath,omitempty"`

	// The maximum number of ECMP next-hops per route associated with the resilient-hash prefix.
	// +eda:ui:title="Max ECMP"
	// +eda:ui:orderpriority=700
	// +eda:ui:columnspan=2
	// +eda:ui:format="number"
	// +kubebuilder:validation:Required
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=64
	// +kubebuilder:default=1
	MaxECMP int32 `json:"maxECMP,omitempty"`
}

type RouteLeaking struct {
	// Reference to a Policy resource to use when evaluating route imports into the DefaultRouter.
	// +eda:ui:title="Import Policy"
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=300
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	ImportPolicy string `json:"importPolicy"`
	// Reference to a Policy resource to use when evaluating route exports from the DefaultRouter.
	// +eda:ui:title="Export Policy"
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=300
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	ExportPolicy string `json:"exportPolicy"`
}

type BGP struct {
	// Enable or disable BGP.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:boolean
	// +kubebuilder:default=false
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=500
	// +eda:ui:title="Enable BGP"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled,omitempty"`

	// Autonomous System number for BGP.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=4294967295
	// +eda:ui:visibleif="spec.bgp.enabled === true"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=600
	// +eda:ui:title="Autonomous System"
	AutonomousSystem int64 `json:"autonomousSystem,omitempty"`

	// Parameters relating to the IPv4 unicast AFI/SAFI.
	// +eda:ui:title="IPv4 Unicast"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=750
	// +eda:ui:visibleif=`spec.bgp.enabled === true`
	IPV4Unicast *IPV4Unicast `json:"ipv4Unicast,omitempty"`
	// Parameters relating to the IPv6 unicast AFI/SAFI.
	// +eda:ui:title="IPv6 Unicast"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=770
	// +eda:ui:visibleif=`spec.bgp.enabled === true`
	IPV6Unicast *IPV6Unicast `json:"ipv6Unicast,omitempty"`
	// Reference to a Policy CR that will be used to filter routes advertised to peers.
	// +eda:ui:title="Export Policy"
	// +eda:ui:orderpriority=780
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="exportimportpolicy"
	// +eda:ui:visibleif="spec.bgp.enabled === true"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	ExportPolicies []string `json:"exportPolicies,omitempty"`
	// Reference to a Policy CR that will be used to filter routes received from peers.
	// +eda:ui:title="Import Policy"
	// +eda:ui:orderpriority=790
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="exportimportpolicy"
	// +eda:ui:visibleif="spec.bgp.enabled === true"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	ImportPolicies []string `json:"importPolicies,omitempty"`
	// Enable rapid withdrawal in BGP.
	// +kubebuilder:default=true
	// +eda:ui:visibleif="spec.bgp.enabled === true"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=800
	// +eda:ui:title="Enable Rapid Withdrawal"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	RapidWithdrawl *bool `json:"rapidWithdrawl,omitempty"`

	// Wait for FIB installation before advertising routes.
	// +kubebuilder:default=false
	// +eda:ui:visibleif="spec.bgp.enabled === true"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=900
	// +eda:ui:title="Wait for FIB Installation"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	WaitForFIBInstall *bool `json:"waitForFIBInstall,omitempty"`

	// Minimum wait time before advertising routes post BGP restart.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=3600
	// +kubebuilder:default=0
	// +eda:ui:visibleif="spec.bgp.enabled === true"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:orderpriority=1000
	// +eda:ui:title="Min Wait To Advertise Time"
	MinWaitToAdvertiseSeconds int32 `json:"minWaitToAdvertiseSeconds,omitempty"`

	// +eda:ui:visibleif=`spec.bgp.enabled === true`
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:singlelinegroup="BGPPreference"
	// +eda:ui:orderpriority=1100
	// +eda:ui:title="iBGP Preference"
	// Preference to be set for iBGP [default=170].
	// +kubebuilder:default=170
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=255
	IBGPPreference int32 `json:"ibgpPreference,omitempty"`

	// +eda:ui:visibleif=`spec.bgp.enabled === true`
	// +eda:ui:columnspan=2
	// +eda:ui:category="BGP"
	// +eda:ui:singlelinegroup="BGPPreference"
	// +eda:ui:orderpriority=1100
	// +eda:ui:title="eBGP Preference"
	// Preference to be set for eBGP [default=170].
	// +kubebuilder:default=170
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=255
	EBGPPreference int32 `json:"ebgpPreference,omitempty"`

	// Keychain to be used for authentication
	// +eda:ui:orderpriority=1500
	// +eda:ui:columnspan=2
	// +eda:ui:title="Keychain"
	Keychain string `json:"keychain,omitempty"`

	// IP aliasing configuration.
	// +eda:ui:title="IP Alias Nexthops"
	// +eda:ui:orderpriority=1600
	// +eda:ui:columnspan=4
	// +listType=map
	// +listMapKey=nextHop
	IPAliasNexthops []*IPAliasNexthop `json:"ipAliasNexthops,omitempty"`
}

type IPAliasNexthop struct {
	// The nexthop IP address to track for the IP alias.
	// +kubebuilder:validation:Required
	// +eda:ui:title="IP Alias Address"
	// +eda:ui:orderpriority=100
	// +eda:ui:columnspan=2
	// +eda:ui:format="ip"
	NextHop string `json:"nextHop"`

	// When not set the ES is used in an all active mode. This references the TopoNode object and when set, the DF algorithm is configured to type preference and the selected Node is set with a higher preference value. All other Nodes have a lower value configured.
	// +eda:ui:title="Preferred Active Node"
	// +eda:ui:orderpriority=200
	// +eda:ui:columnspan=2
	PrefActiveNode string `json:"preferredActiveNode,omitempty"`

	// 10 byte Ethernet Segment Identifier, if not set a type 0 ESI is generated.
	// +kubebuilder:default="auto"
	// +eda:ui:orderpriority=500
	// +eda:ui:title="ESI"
	// +eda:ui:columnspan=2
	ESI string `json:"esi,omitempty"`
}

type IPV4Unicast struct {
	// Enables the IPv4 unicast AFISAFI.
	// +eda:ui:title="Enabled"
	// +eda:ui:orderpriority=400
	// +eda:ui:columnspan=2
	// +kubebuilder:default=false
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled"`
	// Enables advertisement of IPv4 Unicast routes with IPv6 next-hops to peers.
	// +eda:ui:title="Advertise IPv6 Next Hops"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	// +eda:ui:visibleif=`self.enabled === true`
	// +eda:ui:singlelinegroup="ipv6nexthops"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	AdvertiseIPv6NextHops *bool `json:"advertiseIPv6NextHops,omitempty"`
	// Enables the advertisement of the RFC 5549 capability to receive IPv4 routes with IPv6 next-hops.
	// +eda:ui:title="Receive IPv6 Next Hops"
	// +eda:ui:orderpriority=600
	// +eda:ui:columnspan=2
	// +eda:ui:visibleif=`self.enabled === true`
	// +eda:ui:singlelinegroup="ipv6nexthops"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ReceiveIPv6NextHops *bool `json:"receiveIPv6NextHops,omitempty"`
	CommonAFISAFIConfig `json:",inline"`
}

type IPV6Unicast struct {
	// Enables the IPv6 unicast AFISAFI
	// +eda:ui:title="Enabled"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +kubebuilder:default=false
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled             *bool `json:"enabled"`
	CommonAFISAFIConfig `json:",inline"`
}

type CommonAFISAFIConfig struct {
	// Enable multipath.
	// +eda:ui:orderpriority=5000
	// +eda:ui:title="Multipath"
	// +eda:ui:visibleif=`self.enabled === true`
	Multipath *Multipath `json:"multipath,omitempty"`
	// Reference to a Policy resource to use when evaluating route imports into the Router for this address family.
	// +eda:ui:title="Import Policies"
	// +eda:ui:orderpriority=8000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:MinItems=1
	// +kubebuilder:validation:MaxItems=5
	ImportPolicies []string `json:"importPolicies,omitempty"`
	// Reference to a Policy resource to use when evaluating route exports from the Router for this address family.
	// +eda:ui:title="Export Policies"
	// +eda:ui:orderpriority=8000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:MinItems=1
	// +kubebuilder:validation:MaxItems=5
	ExportPolicies []string `json:"exportPolicies,omitempty"`
}

type Multipath struct {
	// The maximum number of BGP ECMP next-hops for BGP routes with an NLRI belonging to the address family of this configuration context.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=256
	// +eda:ui:title="Maximum Number of Paths"
	// +eda:ui:orderpriority=1400
	// +eda:ui:columnspan=2
	MaxAllowedPaths int32 `json:"maxAllowedPaths"`
	// When set to true, BGP is allowed to build a multipath set using BGP routes with different neighbor AS (most recent AS in the AS_PATH), When set to false, BGP is only allowed to use non-best paths for ECMP if they meet the multipath criteria and they have the same neighbor AS as the best path.
	// +eda:ui:title="Allow Multiple Autonomous Systems Per Path"
	// +eda:ui:orderpriority=1500
	// +eda:ui:columnspan=2
	// +kubebuilder:default=true
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	AllowMultipleAS *bool `json:"allowMultipleAS"`
}

// RouterStatus defines the observed state of Router
// +kubebuilder:storageversion
type RouterStatus struct {
	// Indicates the health score of the Router.
	// +eda:ui:title="Health Score"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`

	// Explains the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`

	// Operational state of the Router.
	// +eda:ui:title="Operational State"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`

	// Timestamp of the last state change.
	// +eda:ui:title="Last Change"
	// +eda:ui:format="date-time"
	LastChangeTime string `json:"lastChangeTime,omitempty"`

	// VNI in use for this Router.
	// +eda:ui:title="VNI"
	VNI int64 `json:"vni,omitempty"`

	// EVI in use for this Router.
	// +eda:ui:title="EVI"
	EVI int64 `json:"evi,omitempty"`

	// Vxlan tunnel index in use.
	// +eda:ui:title="Tunnel Index"
	TunnelIndex int64 `json:"tunnelIndex,omitempty"`

	// Import route target for this Router.
	// +eda:ui:title="Import Target"
	ImportTarget string `json:"importTarget,omitempty"`

	// Export route target for this Router.
	// +eda:ui:title="Export Target"
	ExportTarget string `json:"exportTarget,omitempty"`

	// Number of nodes on which the Router is configured.
	// +eda:ui:title="Number of Nodes"
	NumNodes int64 `json:"numNodes,omitempty"`

	// List of nodes on which the Router is deployed.
	// +eda:ui:title="Nodes"
	Nodes []string `json:"nodes,omitempty"`

	// List of RoutedInterfaces attached to the router.
	// +eda:ui:title="Routed Interfaces"
	RoutedInterfaces []string `json:"routedInterfaces,omitempty"`

	// List of IRBInterfaces attached to the router.
	// +eda:ui:title="IRB Interfaces"
	IRBInterfaces []string `json:"irbInterfaces,omitempty"`

	// List of BGPPeers attached to the router.
	// +eda:ui:title="BGP Peers"
	BGPPeers []string `json:"bgpPeers,omitempty"`

	// List of OSPFInstances configured on the router.
	// +eda:ui:title="OSPF Instances"
	OSPFInstances []OSPFInstanceInfo `json:"ospfInstances,omitempty"`

	// IS-IS instance configured on the router.
	// +eda:ui:title="IS-IS Instance"
	ISISInstance *ISISInstanceInfo `json:"isisInstance,omitempty"`
}

type OSPFInstanceInfo struct {
	Name    string         `json:"name"`
	Version string         `json:"version,omitempty"`
	Areas   []OSPFAreaInfo `json:"areas,omitempty"`
}

type OSPFAreaInfo struct {
	AreaID     string   `json:"id"`
	Interfaces []string `json:"interfaces,omitempty"`
}

type ISISInstanceInfo struct {
	Name       string   `json:"name"`
	Interfaces []string `json:"interfaces,omitempty"`
}

type OperState struct {
	Name             string `json:"name"`
	OperationalState string `json:"operationalState,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routers,scope=Namespaced
// +groupName=services.eda.nokia.com
// Router is the Schema for the routers API
// +kubebuilder:printcolumn:name="VNI",type=string,JSONPath=`.status.vni`
// +kubebuilder:printcolumn:name="EVI",type=string,JSONPath=`.status.evi`
// +kubebuilder:printcolumn:name="Import Target",type=string,JSONPath=`.status.importTarget`
// +kubebuilder:printcolumn:name="Export Target",type=string,JSONPath=`.status.exportTarget`
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// +kubebuilder:storageversion
type Router struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RouterSpec   `json:"spec,omitempty"`
	Status RouterStatus `json:"status,omitempty"`
}

// +kubebuilder:object:root=true
// RouterList contains a list of Router
// +kubebuilder:storageversion
type RouterList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []Router `json:"items"`
}

func init() {
	SchemeBuilder.Register(&Router{}, &RouterList{})
}

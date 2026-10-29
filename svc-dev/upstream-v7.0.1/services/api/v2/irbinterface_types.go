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

var KIRBInterfaceGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "IRBInterface"}

// The IRBInterface enables the configuration and management of Layer 3 interfaces associated with a BridgeDomain. This resource allows for the specification of various parameters, including IP MTU, learning of unsolicited ARPs, IPv4 and IPv6 addresses, and unnumbered interface settings. It also supports advanced features such as BFD configuration, Virtual IP discovery, and ARP/ND-related settings like Proxy ARP/ND and EVPN route advertisement.
// +kubebuilder:storageversion
type IRBInterfaceSpec struct {
	// The description of the IRBInterface.
	// +eda:ui:title="Description"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=75
	// +eda:ui:singlelinegroup="Description"
	// +kubebuilder:validation:Optional
	Description string `json:"description,omitempty"`
	// Reference to a BridgeDomain.
	// +eda:ui:title="Bridge Domain"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:singlelinegroup="BridgedomainRouter"
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"bridgedomains"}`
	BridgeDomain string `json:"bridgeDomain"`
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:singlelinegroup="BridgedomainRouter"
	// Reference to a Router.
	// +eda:ui:title="Router"
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"routers"}`
	Router string `json:"router"`
	// IP MTU for the IRBInterface [default=1500].
	// +kubebuilder:validation:Minimum=1280
	// +kubebuilder:validation:Maximum=9486
	// +kubebuilder:default=1500
	// +eda:ui:orderpriority=200
	// +eda:ui:columnspan=2
	// +eda:ui:title="IP MTU"
	IPMTU int32 `json:"ipMTU,omitempty"`
	// Configures IP addresses on the IRBInterface.
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=400
	// +eda:ui:title="IP Addresses"
	IPAddresses []*InterfaceIPAddress `json:"ipAddresses,omitempty"`
	// The gateway MAC to use on the anycast address, if left empty the node will automatically assign one.
	// +eda:ui:orderpriority=575
	// +eda:ui:title="Anycast GW MAC"
	// +eda:ui:columnspan=2
	// +eda:ui:format="macAddr"
	AnycastGatewayMAC string `json:"anycastGatewayMAC,omitempty"`
	// Configuration for Virtual IP discovery on the interface.
	// +eda:ui:title="Virtual IP Discovery"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=600
	// +listType=map
	// +listMapKey=address
	VirtualIPDiscovery []*VirtualIPDiscovery `json:"virtualIPDiscovery,omitempty"`
	// Enable BFD on the IRBInterface.
	// +eda:ui:title="BFD Configuration"
	// +eda:ui:orderpriority=700
	BFD *BFD `json:"bfd,omitempty"`
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=800
	// Manages actions on traffic at Ingress.
	// +eda:ui:title="Ingress Actions"
	Ingress Ingress `json:"ingress,omitempty"`
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=900
	// Manages actions on traffic at Egress.
	// +eda:ui:title="Egress Actions"
	Egress Egress `json:"egress,omitempty"`
	// Controls the type of ARP/ND entries to advertise.
	// +eda:ui:title="EVPN Route Advertisement Type"
	// +eda:ui:orderpriority=1000
	EVPNRouteAdvertisementType EVPNRouteAdvertisementType `json:"evpnRouteAdvertisementType,omitempty"`
	// +eda:ui:orderpriority=1100
	// Configures host route population based on ARP entries.
	// +eda:ui:title="Host Route Population"
	HostRoutePopulate *HostRoutes `json:"hostRoutePopulate,omitempty"`
	// L3 Proxy ARP and ND configuration.
	// +eda:ui:title="L3 Proxy ARP/ND"
	// +eda:ui:orderpriority=1200
	L3ProxyARPND L3ProxyARPND `json:"l3ProxyARPND,omitempty"`
	// IPv4 parameters that are not applicable to IPv6.
	// +eda:ui:title="IPv4-specific Parameters"
	// +eda:ui:orderpriority=1300
	IPv4 *IPv4Parameters `json:"ipv4,omitempty"`
	// IPv6 parameters that are not applicable to IPv4.
	// +eda:ui:title="IPv6-specific Parameters"
	// +eda:ui:orderpriority=1400
	IPv6 *IPv6Parameters `json:"ipv6,omitempty"`
	// Index Allocation strategy for the IRBInterface.
	// +eda:ui:title="Index Allocation"
	// +eda:ui:orderpriority=15000
	// +kubebuilder:validation:Optional
	// +kubebuilder:default={"mode":"GlobalPool"}
	IndexAllocation *IndexAllocation `json:"indexAllocation,omitempty"`
}

type IndexAllocation struct {
	// Strategy for allocating interface indices. Options are GlobalPool (default), PerNodePool, or Manual.
	// +eda:ui:title="Mode"
	// +eda:ui:orderpriority=1000
	// +kubebuilder:validation:Enum=GlobalPool;PerNodePool;Manual
	// +kubebuilder:default=GlobalPool
	Mode string `json:"mode,omitempty"`
	// Name of the index pool to use when Mode is set to PerNodePool. Ignored for Manual and GlobalPool modes.
	// +kubebuilder:validation:Optional
	// +kubebuilder:default=irb-subif-pool
	// +eda:ui:title="Index Pool"
	// +eda:ui:visibleif=`self.mode==="PerNodePool"`
	// +eda:ui:orderpriority=2000
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	IndexPool string `json:"indexPool,omitempty"`
	// Index value to use when Mode is set to Manual. Ignored for other modes.
	// +eda:ui:title="Manual Index"
	// +eda:ui:visibleif=`self.mode==="Manual"`
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=4094
	// +kubebuilder:validation:Optional
	Index int32 `json:"index,omitempty"`
}

type InterfaceIPAddress struct {
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=400
	// IPv4 address in IP/mask form, e.g., 192.168.0.1/24.
	// +eda:ui:title="IPv4 Addresses"
	IPV4Address *IRBIPPrefix `json:"ipv4Address,omitempty"`
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=500
	// IPv6 address in IP/mask form, e.g., fc00::1/120.
	// +eda:ui:title="IPv6 Addresses"
	IPV6Address *IRBIPPrefix `json:"ipv6Address,omitempty"`
	// Reference to a TopoNode resource, if not specified the IP address will be assigned to all nodes on which the IRB is deployed.  If specified the IP address will be assigned to the specified node.
	// +eda:ui:title="Node"
	// +eda:ui:orderpriority=550
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"toponodes"}`
	Node string `json:"node,omitempty"`
}

type IRBIPPrefix struct {
	// IP Address and prefix length in CIDR notation.
	// +eda:ui:uniquekey=true
	// +eda:ui:title="IP Prefix"
	// +eda:ui:format="ip"
	// +eda:ui:orderpriority=1000
	// +kubebuilder:validation:Required
	IPPrefix string `json:"ipPrefix"`
	// Indicates which address to use as primary.
	// +eda:ui:title="Primary"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="anycastPrimary"
	// +kubebuilder:validation:Optional
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Primary *bool `json:"primary,omitempty"`
	// Indicates if the address is an anycast IRB address.
	// +eda:ui:title="Anycast"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="anycastPrimary"
	// +kubebuilder:validation:Optional
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Anycast *bool `json:"anycast,omitempty"`
}

type VirtualIPDiscovery struct {
	// Virtual IP Address.
	// +eda:ui:title="Address"
	// +eda:ui:orderpriority=1300
	// +eda:ui:columnspan=2
	// +eda:ui:uniquekey=true
	Address string `json:"address"`
	// List of VLANs on the associated BridgeDomain to which the ARP probes are sent.  If left blank, the probes are sent on all VLANs associated with the BridgeDomain.
	// +eda:ui:title="VLANs to Probe"
	// +eda:ui:orderpriority=1400
	// +eda:ui:singlelinegroup="VLANBridgeInterface"
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"vlans"}`
	// +listType=set
	VLANs []string `json:"vlans,omitempty"`
	// List of BridgeInterfaces on the associated MAC-VRF to which the ARP probes are sent. If left blank, the probes are sent on all BridgeInterfaces associated with the BridgeDomain.
	// +eda:ui:title="Bridge Interfaces to Probe"
	// +eda:ui:orderpriority=1400
	// +eda:ui:singlelinegroup="VLANBridgeInterface"
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"bridgeinterfaces"}`
	// +listType=set
	BridgeInterfaces []string `json:"bridgeInterfaces,omitempty"`
	// ARP probe interval in seconds.
	// +default=0
	// +kubebuilder:default=0
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=86400
	// +eda:ui:title="Probe Interval"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=1500
	ProbeIntervalSeconds int32 `json:"probeIntervalSeconds,omitempty"`
	// List of allowed MAC addresses for a discovered virtual IP address.
	// +eda:ui:title="Allowed MAC Addresses"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1600
	// +eda:ui:format="macAddr"
	// +listType=set
	AllowedMACs []string `json:"allowedMACs,omitempty"`
}

type EVPNRouteAdvertisementType struct {
	// Advertise static ARP entries.
	// +kubebuilder:default=false
	// +eda:ui:title="Advertise Static ARP"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1700
	// +eda:ui:singlelinegroup="ARP"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ARPStatic *bool `json:"arpStatic,omitempty"`
	// Advertise dynamic ARP entries.
	// +kubebuilder:default=false
	// +eda:ui:title="Advertise Dynamic ARP"
	// +eda:ui:orderpriority=1700
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ARP"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ARPDynamic *bool `json:"arpDynamic,omitempty"`
	// Advertise static ND entries.
	// +kubebuilder:default=false
	// +eda:ui:title="Advertise Static ND"
	// +eda:ui:orderpriority=1800
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ND"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	NDStatic *bool `json:"ndStatic,omitempty"`
	// Advertise dynamic ND entries.
	// +kubebuilder:default=false
	// +eda:ui:title="Advertise Dynamic ND"
	// +eda:ui:orderpriority=1800
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ND"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	NDDynamic *bool `json:"ndDynamic,omitempty"`
	// Use RFC9135-based symmetric mode for ARP/ND host route advertisements.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Use RFC9135 Symmetric Mode"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	RFC9135SymmetricMode *bool `json:"rfc9135SymmetricMode,omitempty"`
}

// IRBInterfaceStatus defines the observed state of IRBInterface
// +kubebuilder:storageversion
type IRBInterfaceStatus struct {
	// Indicates the health score of the VNET.
	// +eda:ui:title="Health Score"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`

	// Explains the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`

	// Operational state of the VNET.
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

	// Details of the interfaces associated with the IRB.
	// +eda:ui:title="Interface Statuses"
	Interfaces []*InterfaceStatus `json:"interfaces,omitempty"`
}

type InterfaceStatus struct {
	// Interface details.
	InterfaceInfo `json:",inline"`

	// Administrative status of the SubInterface.
	// +eda:ui:title="Enabled"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled,omitempty"`

	// Current operational state of the SubInterface.
	// +eda:ui:title="Operational State"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`

	// Timestamp of when this SubInterface last changed state.
	// +eda:ui:title="Last Change"
	LastChangeTime string `json:"lastChangeTime,omitempty"`
}

type InterfaceInfo struct {
	// Node specific interface name.
	// +eda:ui:title="Node Interface"
	NodeInterface string `json:"nodeInterface"`

	// List of IPv4 addresses
	// +eda:ui:title="IPv4 Addresses"
	IPv4Addresses []*IRBIPPrefix `json:"ipv4Addresses,omitempty"`
	// List of IPv6 addresses
	// +eda:ui:title="IPv6 Addresses"
	IPv6Addresses []*IRBIPPrefix `json:"ipv6Addresses,omitempty"`

	// Reference to Node object.
	// +eda:ui:title="Node"
	Node string `json:"node"`

	// Operating System of the Node.
	// +eda:ui:title="Operating System"
	OperatingSystem string `json:"operatingSystem,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=irbinterfaces,scope=Namespaced
// +kubebuilder:printcolumn:name="MTU",type=string,JSONPath=`.spec.ipMTU`
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// IRBInterface is the Schema for the irbinterfaces API
// +kubebuilder:storageversion
type IRBInterface struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   IRBInterfaceSpec   `json:"spec,omitempty"`
	Status IRBInterfaceStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// IRBInterfaceList contains a list of IRBInterface
// +kubebuilder:storageversion
type IRBInterfaceList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []IRBInterface `json:"items"`
}

func init() {
	SchemeBuilder.Register(&IRBInterface{}, &IRBInterfaceList{})
}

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

var KRoutedInterfaceGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "RoutedInterface"}

// The RoutedInterface enables the configuration and management of Layer 3 interfaces for routing traffic between different networks. This resource allows for specifying an underlying Interface and Router, configuring VLAN IDs, and setting the IP MTU. It also supports the learning of unsolicited ARPs, defining both IPv4 and IPv6 addresses, and enabling unnumbered interfaces. Advanced features such as BFD configuration, Proxy ARP/ND, and ARP timeout settings are included to ensure robust and efficient routing.
// +kubebuilder:storageversion
type RoutedInterfaceSpec struct {
	// The description of the RoutedInterface.
	// +eda:ui:title="Description"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=75
	// +eda:ui:singlelinegroup="Description"
	// +kubebuilder:validation:Optional
	Description string `json:"description,omitempty"`
	// Reference to an Interface to use for attachment.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Interface"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:singlelinegroup="InterfaceRouter"
	// +eda:ui:autocomplete=`{"group":"interfaces.eda.nokia.com", "resource":"interfaces"}`
	Interface string `json:"interface"`
	// +kubebuilder:validation:Required
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:singlelinegroup="InterfaceRouter"
	// Reference to a Router.
	// +eda:ui:title="Router"
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"routers"}`
	Router string `json:"router"`
	// Single value between 1-4094 support, ranges supported in the format x-y,x-y, or the special keyword null, any, untagged or pool for auto allocation.
	// +kubebuilder:default="pool"
	// +eda:ui:title="VLAN ID"
	// +eda:ui:orderpriority=200
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="VLANIDVLANPool"
	VLANID string `json:"vlanID,omitempty"`
	// Reference to a VLAN pool to use for allocations.
	// +kubebuilder:default="vlan-pool"
	// +eda:ui:title="VLAN Pool"
	// +eda:ui:orderpriority=201
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="VLANIDVLANPool"
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	// +eda:ui:visibleif=`spec.vlanID === "pool"`
	VLANPool string `json:"vlanPool,omitempty"`
	// IP MTU for the RoutedInterface.
	// +kubebuilder:validation:Minimum=1280
	// +kubebuilder:validation:Maximum=9486
	// +kubebuilder:default=1500
	// +eda:ui:orderpriority=300
	// +eda:ui:columnspan=2
	// +eda:ui:title="IP MTU"
	IPMTU int32 `json:"ipMTU,omitempty"`
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=500
	// List of IPv4 addresses in IP/mask form, e.g., 192.168.0.1/24.
	// +eda:ui:title="IPv4 Addresses"
	// +listType=map
	// +listMapKey=ipPrefix
	IPv4Addresses []InterfaceIPPrefix `json:"ipv4Addresses,omitempty"`
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=600
	// List of IPv6 addresses in IP/mask form, e.g., fc00::1/120.
	// +eda:ui:title="IPv6 Addresses"
	// +listType=map
	// +listMapKey=ipPrefix
	IPv6Addresses []InterfaceIPPrefix `json:"ipv6Addresses,omitempty"`
	// Enables BFD on the RoutedInterface.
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
	// L3 Proxy ARP and ND configuration.
	// +eda:ui:title="L3 Proxy ARP/ND"
	// +eda:ui:orderpriority=1000
	L3ProxyArpNd L3ProxyARPND `json:"l3ProxyARPND,omitempty"`
	// IPv4 parameters that are not applicable to IPv6.
	// +eda:ui:title="IPv4-specific Parameters"
	// +eda:ui:orderpriority=1300
	IPv4 *IPv4Parameters `json:"ipv4,omitempty"`
	// IPv6 parameters that are not applicable to IPv4.
	// +eda:ui:title="IPv6-specific Parameters"
	// +eda:ui:orderpriority=1400
	IPv6 *IPv6Parameters `json:"ipv6,omitempty"`
	// Configures host route population based on ARP/ND entries.
	// +eda:ui:title="Host Routes"
	// +eda:ui:orderpriority=1100
	HostRoutePopulate *HostRoutes `json:"hostRoutePopulate,omitempty"`
}

type L3ProxyARPND struct {
	// Select whether Proxy ARP should be enabled.
	// +kubebuilder:default=false
	// +eda:ui:singlelinegroup="ARPND"
	// +eda:ui:title="Proxy ARP Enabled"
	// +eda:ui:orderpriority=2100
	// +eda:ui:columnspan=2
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ProxyARP *bool `json:"proxyARP,omitempty"`
	// +eda:ui:singlelinegroup="ARPND"
	// Select whether Proxy ND should be enabled.
	// +kubebuilder:default=false
	// +eda:ui:title="Proxy ND Enabled"
	// +eda:ui:orderpriority=2100
	// +eda:ui:columnspan=2
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ProxyND *bool `json:"proxyND,omitempty"`
}

// RoutedInterfaceStatus defines the observed state of RoutedInterface
// +kubebuilder:storageversion
type RoutedInterfaceStatus struct {
	// Indicates the health score of the RoutedInterface.
	// +eda:ui:title="Health Score"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`

	// Indicates the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`

	// Operational state of the RoutedInterface.
	// +eda:ui:title="Operational State"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`

	// The time when the state of the resource last changed.
	// +eda:ui:title="Last Change"
	// +eda:ui:format="date-time"
	LastChangeTime string `json:"lastChangeTime,omitempty"`

	// Sub-interface status within the RoutedInterface.
	// +eda:ui:title="Sub-Interfaces Status"
	Subinterfaces []SubinterfaceStatus `json:"subinterfaces,omitempty"`
}

type InterfaceIPPrefix struct {
	// IP Address and prefix length in CIDR notation.
	// +eda:ui:uniquekey=true
	// +eda:ui:title="IP Prefix"
	// +eda:ui:format="ip"
	// +eda:ui:orderpriority=1000
	// +kubebuilder:validation:Required
	IPPrefix string `json:"ipPrefix"`
	// Indicates which address to use as primary.
	// +eda:ui:title="Primary"
	// +kubebuilder:validation:Optional
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Primary *bool `json:"primary,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routedinterfaces,scope=Namespaced
// +kubebuilder:printcolumn:name="MTU",type=string,JSONPath=`.spec.ipMtu`
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// +kubebuilder:printcolumn:name="Age",type="date",JSONPath=".metadata.creationTimestamp"
// RoutedInterface is the Schema for the routedinterfaces API
// +kubebuilder:storageversion
type RoutedInterface struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RoutedInterfaceSpec   `json:"spec,omitempty"`
	Status RoutedInterfaceStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// RoutedInterfaceList contains a list of RoutedInterface
// +kubebuilder:storageversion
type RoutedInterfaceList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []RoutedInterface `json:"items"`
}

func init() {
	SchemeBuilder.Register(&RoutedInterface{}, &RoutedInterfaceList{})
}

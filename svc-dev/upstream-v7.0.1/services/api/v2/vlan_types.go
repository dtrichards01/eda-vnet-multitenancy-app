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

var KVLANGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "VLAN"}

// +enum
// +kubebuilder:storageversion
type MACDuplicationDetectionActionEnumType string

const (
	VLANActionTypeBLACKHOLE    MACDuplicationDetectionActionEnumType = "Blackhole"
	VLANActionTypeOPERDOWN     MACDuplicationDetectionActionEnumType = "OperDown"
	VLANActionTypeSTOPLEARNING MACDuplicationDetectionActionEnumType = "StopLearning"
	VLANActionTypeBRIDGEDOMAIN MACDuplicationDetectionActionEnumType = "BridgeDomainAction"
)

// The VLAN enables the configuration and management of VLAN and their association with BridgeDomains. This resource allows for specifying the associated BridgeDomain, selecting interfaces based on label selectors, and configuring VLAN IDs with options for auto-allocation from a VLAN pool. It also supports advanced configurations such as ingress and egress traffic management, and overrides for MAC Duplication Detection actions when enabled in the associated BridgeDomain.
// +kubebuilder:storageversion
type VLANSpec struct {
	// The description of the VLAN.
	// +eda:ui:title="Description"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=75
	// +eda:ui:singlelinegroup="Description"
	// +kubebuilder:validation:Optional
	Description string `json:"description,omitempty"`

	// Reference to a BridgeDomain or SimpleBridgeDomain.
	// +eda:ui:title="Bridge Domain"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="BridgeDomainInterfaceSelector"
	// +eda:ui:orderpriority=100
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"bridgedomains"}`
	BridgeDomain string `json:"bridgeDomain"`
	// Interfaces to use for attachment to this VLAN based on the label selector.  Selects Interfaces based on their associated labels.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Interface Selector"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:singlelinegroup="BridgeDomainInterfaceSelector"
	// +eda:ui:format="labelselector"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"interfaces.eda.nokia.com","kind":"Interface"}`
	// +listType=set
	InterfaceSelectors []string `json:"interfaceSelectors"`
	// Single value between 1-4094 support, ranges supported in the format x-y,x-y, or the special keyword null, any, untagged or pool for auto allocation.
	// +kubebuilder:default="pool"
	// +eda:ui:title="VLAN ID"
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="VLANVIDVLANPool"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=300
	VLANID string `json:"vlanID,omitempty"`
	// Reference to a VLAN pool to use for allocations. [default="vlan-pool"]
	// +eda:ui:title="VLAN Pool"
	// +eda:ui:singlelinegroup="VLANVIDVLANPool"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=300
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	VLANPool string `json:"vlanPool,omitempty"`
	// The Uplink between your access breakout switch and your leaf switch.
	// +eda:ui:title="Uplink"
	Uplink Uplink `json:"uplink,omitempty"`
	// Manages actions on traffic at Ingress.
	// +eda:ui:title="Ingress"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=400
	Ingress Ingress `json:"ingress,omitempty"`
	// Manages actions on traffic at Egress.
	// +eda:ui:title="Egress"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=500
	Egress Egress `json:"egress,omitempty"`
	// If Mac Duplication Detection is enabled on the associated Bridge Domain, this property will override the MDD action set in the BridgeDomain.
	// +kubebuilder:validation:Enum=Blackhole;OperDown;StopLearning;BridgeDomainAction
	// +eda:ui:title="MAC Duplication Detection Action"
	// +eda:ui:orderpriority=600
	MACDuplicationDetectionAction MACDuplicationDetectionActionEnumType `json:"macDuplicationDetectionAction,omitempty"`
	// L2 MTU specifies the maximum sized Ethernet frame that can be transmitted on the subinterface. If a frame exceeds this size it is discarded. If the l2-mtu of the subinterface exceeds the port-mtu of the associated interface, the subinterface will remain operationally down.
	// +eda:ui:title="L2 MTU"
	// +eda:ui:orderpriority=700
	// +kubebuilder:validation:Minimum=1450
	// +kubebuilder:validation:Maximum=9500
	L2MTU int32 `json:"l2MTU,omitempty"`
	// Name of the Split Horizon Group to be used for this VLAN.  All subinterfaces within this VLAN will be members of this Split Horizon Group.
	// +eda:ui:title="Split Horizon Group"
	// +eda:ui:orderpriority=800
	SplitHorizonGroup string `json:"splitHorizonGroup,omitempty"`
}

type Uplink struct {
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Uplink Selector"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="uplink"
	// +eda:ui:format="labelselector"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"core.eda.nokia.com","kind":"TopoLink"}`
	// +eda:ui:orderpriority=350
	// Selects TopoLinks which connect a leaf switch to a breakout switch. This is the uplink between your access breakout switch and your leaf switch.  There can only be a single TopoLink between the access breakout switch and the leaf switch, if more than one TopoLink is present between two devices the transaction will fail.
	// +listType=set
	UplinkSelectors []string `json:"uplinkSelectors,omitempty"`
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Uplink VLAN Pool"
	// +eda:ui:singlelinegroup="uplink"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=370
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	// A VLAN from this pool will be utilized to isolate traffic from the VLAN on the access breakout switch to the leaf switch on the selected uplink TopoLink.
	UplinkVLANPool string `json:"uplinkVLANPool,omitempty"`
	// +kubebuilder:validation:Optional
	// +kubebuilder:default="pool"
	// +eda:ui:title="Uplink VLAN ID"
	// +eda:ui:singlelinegroup="uplink"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=370
	// The VLAN ID to be utilized to isolate traffic from the VLAN on the access breakout switch to the leaf switch on the selected uplink TopoLink.
	UplinkVLANID string `json:"uplinkVLANID,omitempty"`
	// Manages actions on traffic at Ingress of the Local endpoint of the Uplink.
	// +eda:ui:title="Ingress"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=400
	Ingress Ingress `json:"ingress,omitempty"`
	// Manages actions on traffic at Egress of the Local endpoint of the Uplink.
	// +eda:ui:title="Egress"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=500
	Egress Egress `json:"egress,omitempty"`
}

type VLANStatus struct {
	// Indicates the health score of the VNET.
	// +eda:ui:title="Health"
	// +eda:ui:orderpriority=200
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Health"
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`
	// Indicates the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:orderpriority=300
	HealthScoreReason string `json:"healthScoreReason,omitempty"`
	// Operational state of the VNET.
	// +eda:ui:title="Operational State"
	// +eda:ui:orderpriority=100
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Health"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`
	// The time when the state of the resource last changed.
	// +eda:ui:title="Last Change"
	// +eda:ui:format="date-time"
	// +eda:ui:orderpriority=400
	LastChangeTime string `json:"lastChangeTime,omitempty"`
	// Total number of sub-interfaces configured by the VNET.
	// +eda:ui:title="Number of Sub Interfaces"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Subinterfaces"
	NumSubInterfaces int64 `json:"numSubinterfaces,omitempty"`
	// Total number of sub-interfaces configured by the VNET which are oper-down.
	// +eda:ui:title="Number of Sub Interfaces Oper Down"
	// +eda:ui:orderpriority=600
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Subinterfaces"
	NumSubinterfacesOperDown int64 `json:"numSubinterfacesOperDown,omitempty"`
	// List of members in this Interface.
	// +eda:ui:title="Sub Interfaces"
	// +eda:ui:orderpriority=700
	Subinterfaces []SubinterfaceStatus `json:"subinterfaces,omitempty"`
	// List of uplinks in this Interface.
	// +eda:ui:title="Uplinks"
	// +eda:ui:orderpriority=800
	Uplinks []SubinterfaceStatus `json:"uplinks,omitempty"`
}

type SubinterfaceStatus struct {
	// The administrative status of the SubInterface.
	// +eda:ui:title="Enabled"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled,omitempty"`
	// Indicates the current operational state of the SubInterface.
	// +eda:ui:title="Operational State"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`
	// Indicates when this SubInterface last changed state.
	// +eda:ui:title="Last Change"
	LastChangeTime string `json:"lastChangeTime,omitempty"`
	// Node specific interface name.
	// +eda:ui:title="Node Interface"
	NodeInterface string `json:"nodeInterface"`
	// Normalized interface name.
	// +eda:ui:title="Interface"
	Interface string `json:"interface"`
	// Eda interface resource.
	// +eda:ui:title="Interface Resource"
	InterfaceResource string `json:"interfaceResource"`
	// Reference to Node object.
	// +eda:ui:title="Node"
	Node string `json:"node"`
	// Operating System of the Node.
	// +eda:ui:title="Operating System"
	OperatingSystem string `json:"operatingSystem,omitempty"`
	// vlan assigned to this subinterface.
	// +eda:ui:title="VLAN ID"
	VLANID string `json:"vlanID,omitempty"`
	// Index allocated to the subinterface on the associated interface for the given VLAN.
	// +eda:ui:title="Sub Interface Index"
	SubinterfaceIndex int64 `json:"subinterfaceIndex,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=vlans,scope=Namespaced
// +kubebuilder:printcolumn:name="BridgeDomain",type=string,JSONPath=`.spec.bridgeDomain`
// +kubebuilder:printcolumn:name="OperDown SubIf",type=string,JSONPath=`.status.numSubinterfacesOperDown`
// +kubebuilder:printcolumn:name="Total SubIf",type=string,JSONPath=`.status.numSubinterfaces`
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// +kubebuilder:printcolumn:name="Age",type="date",JSONPath=".metadata.creationTimestamp"
// VLAN is the Schema for the vlans API
// +kubebuilder:storageversion
type VLAN struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   VLANSpec   `json:"spec,omitempty"`
	Status VLANStatus `json:"status,omitempty"`
}

// +kubebuilder:object:root=true
// VLANList contains a list of VLAN
// +kubebuilder:storageversion
type VLANList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []VLAN `json:"items"`
}

func init() {
	SchemeBuilder.Register(&VLAN{}, &VLANList{})
}

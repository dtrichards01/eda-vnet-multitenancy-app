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

var KBridgeInterfaceGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "BridgeInterface"}

// The BridgeInterface enables the attachment of network interfaces to a Bridge Domain. It includes settings for VLAN ID allocation, interface attachment, and actions on ingress and egress traffic. The specification supports integration with other network resources, such as Bridge Domains and Interfaces, and provides advanced features like MAC Duplication Detection with configurable actions.
// +kubebuilder:storageversion
type BridgeInterfaceSpec struct {
	// Reference to a BridgeDomain in which to attach the BridgeInterface.
	// +eda:ui:columnspan=2
	// +eda:ui:category="BridgeInterface"
	// +eda:ui:orderpriority=100
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"bridgedomains"}`
	// +eda:ui:title="Bridge Domain"
	BridgeDomain string `json:"bridgeDomain"`

	// The description of the BridgeInterface.
	// +eda:ui:title="Description"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=75
	// +eda:ui:singlelinegroup="Description"
	// +kubebuilder:validation:Optional
	Description string `json:"description,omitempty"`

	// Single value between 1-4094 support, ranges supported in the format x-y,x-y, or the special keyword null, any, untagged or pool for auto allocation.
	// +eda:ui:singlelinegroup="VLANInterface"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BridgeInterface"
	// +eda:ui:orderpriority=200
	// +eda:ui:title="VLAN ID"
	VLANID string `json:"vlanID"`

	// The Uplink between your access breakout switch and your leaf switch.
	// +eda:ui:title="Uplink"
	Uplink Uplink `json:"uplink,omitempty"`

	// Reference to an Interface resource to attach this BridgeInterface.
	// +eda:ui:singlelinegroup="VLANInterface"
	// +eda:ui:columnspan=2
	// +eda:ui:category="BridgeInterface"
	// +eda:ui:orderpriority=300
	// +eda:ui:autocomplete=`{"group":"interfaces.eda.nokia.com", "resource":"interfaces"}`
	// +eda:ui:title="Interface"
	Interface string `json:"interface"`

	// Override for Mac Duplication Detection action if enabled in the associated BridgeDomain.
	// +kubebuilder:validation:Enum=Blackhole;OperDown;StopLearning;BridgeDomainAction
	// +eda:ui:columnspan=2
	// +eda:ui:category="BridgeInterface"
	// +eda:ui:orderpriority=400
	// +eda:ui:title="MAC Duplication Detection Action"
	MACDuplicationDetectionAction MACDuplicationDetectionActionEnumType `json:"macDuplicationDetectionAction,omitempty"`

	// Manages actions on traffic at Ingress.
	// +eda:ui:title="Ingress Actions"
	Ingress Ingress `json:"ingress,omitempty"`

	// Manages actions on traffic at Egress.
	// +eda:ui:title="Egress Actions"
	Egress Egress `json:"egress,omitempty"`
	// L2 MTU specifies the maximum sized Ethernet frame that can be transmitted on the subinterface. If a frame exceeds this size it is discarded. If the l2-mtu of the subinterface exceeds the port-mtu of the associated interface, the subinterface will remain operationally down.
	// +eda:ui:title="L2 MTU"
	// +eda:ui:orderpriority=700
	// +kubebuilder:validation:Minimum=1450
	// +kubebuilder:validation:Maximum=9500
	L2MTU int32 `json:"l2MTU,omitempty"`
	// Split Horizon Group to be used for this BridgeInterface. The subinterface within this BridgeInterface will be a member of this Split Horizon Group.
	// +eda:ui:title="Split Horizon Group"
	// +eda:ui:orderpriority=800
	SplitHorizonGroup string `json:"splitHorizonGroup,omitempty"`
}

type BridgeInterfaceStatus struct {
	// Indicates the health score of the BridgeInterface.
	// +eda:ui:title="Health Score"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`

	// Indicates the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`

	// Operational state of the BridgeInterface.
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

	// Sub-interfaces status within the BridgeInterface.
	// +eda:ui:title="Sub-Interfaces Status"
	Subinterfaces []SubinterfaceStatus `json:"subinterfaces,omitempty"`

	// Uplinks status within the BridgeInterface.
	// +eda:ui:title="Uplinks Status"
	Uplinks []SubinterfaceStatus `json:"uplinks,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=bridgeinterfaces,scope=Namespaced
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// BridgeInterface is the Schema for the bridgeinterfaces API
// +kubebuilder:storageversion
type BridgeInterface struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   BridgeInterfaceSpec   `json:"spec,omitempty"`
	Status BridgeInterfaceStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// BridgeInterfaceList contains a list of BridgeInterface
// +kubebuilder:storageversion
type BridgeInterfaceList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []BridgeInterface `json:"items"`
}

func init() {
	SchemeBuilder.Register(&BridgeInterface{}, &BridgeInterfaceList{})
}

/*
Copyright 2025.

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
	"fmt"

	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"k8s.io/apimachinery/pkg/runtime/schema"
)

var KWorkflowEdgePingGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "EdgePing"}

type EdgePingType string

const (
	EdgePingTypeGateway  EdgePingType = "Gateway"
	EdgePingTypeEdgeMesh EdgePingType = "EdgeMesh"
	EdgePingTypeEdge     EdgePingType = "Edge"
)

// EdgePingSpec defines the desired state of EdgePing
// +kubebuilder:storageversion
type EdgePingSpec struct {
	// The type of ping to perform.
	// +kubebuilder:validation:Required
	// +kubebuilder:validation:Enum=Gateway;EdgeMesh;Edge
	// +eda:ui:title="Ping type"
	// +eda:ui:summary="The type of ping to perform."
	// +eda:ui:description="The following ping types are supported:\n - Gateway: Ping the gateways in the virtual network from each host\n - EdgeMesh: Perform a ping for every combination of hosts in the virtual network\n - Edge: Ping a specific IP address from a certain EdgeInterface"
	// +eda:ui:orderpriority=100
	// +eda:ui:columnspan=4
	PingType EdgePingType `json:"pingType"`

	// Number of ping packets to send.
	// +kubebuilder:default=1
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=10
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Count"
	// +eda:ui:orderpriority=200
	// +eda:ui:columnspan=4
	Count int32 `json:"count,omitempty"`

	// Virtual network resource to perform the ping in.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="VirtualNetwork"
	// +eda:ui:orderpriority=300
	// +eda:ui:columnspan=4
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"virtualnetworks"}`
	// +eda:ui:visibleif=`spec.pingType==="EdgeMesh" || spec.pingType==="Gateway"`
	VirtualNetwork string `json:"virtualNetwork"`

	// Interface that sends the ping packet(s).
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Source Interface"
	// +eda:ui:orderpriority=400
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="source"
	// +eda:ui:autocomplete=`{"group":"interfaces.eda.nokia.com", "resource":"interfaces"}`
	// +eda:ui:visibleif=`spec.pingType==="Edge"`
	InterfaceResource string `json:"interfaceResource"`

	// Source VLAN ID of the ping packet(s).
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Source VLAN ID"
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=4094
	// +eda:ui:orderpriority=405
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="source"
	// +eda:ui:visibleif=`spec.pingType==="Edge"`
	VLANID int32 `json:"vlanID"`

	// Destination address to ping.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Destination"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=4
	// +eda:ui:visibleif=`spec.pingType==="Edge"`
	Destination string `json:"destination"`
}

func (s EdgePingSpec) String() string {
	spec_str := s.InterfaceResource
	if s.VLANID != 0 {
		spec_str = fmt.Sprintf("%s:%d", spec_str, s.VLANID)
	}
	return spec_str + " -> " + s.Destination
}

// EdgePingStatus defines the observed state of EdgePing
// +kubebuilder:storageversion
type EdgePingStatus struct {
	// Aggregate result of the Flow
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Result"
	Result string `json:"result"`
}

// EdgePing is the Schema for the edgepings API
// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=edgepings,scope=Namespaced
// +kubebuilder:printcolumn:name="Result",type=string,JSONPath=".status.result"
// +kubebuilder:printcolumn:name="Age",type="date",JSONPath=".metadata.creationTimestamp"
// +kubebuilder:storageversion
type EdgePing struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   EdgePingSpec   `json:"spec,omitempty"`
	Status EdgePingStatus `json:"status,omitempty"`
}

// EdgePingList contains a list of EdgePing
// +kubebuilder:object:root=true
// +kubebuilder:storageversion
type EdgePingList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []EdgePing `json:"items"`
}

func init() {
	SchemeBuilder.Register(&EdgePing{}, &EdgePingList{})
}

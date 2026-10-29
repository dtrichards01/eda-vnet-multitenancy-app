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

package v1alpha1

import (
	"fmt"

	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"k8s.io/apimachinery/pkg/runtime/schema"
)

var KWorkflowEdgePingGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "EdgePing"}

type EdgePingType string

const (
	EdgePingTypeGateway  EdgePingType = "gateway"
	EdgePingTypeEdgeMesh EdgePingType = "edgemesh"
	EdgePingTypeEdge     EdgePingType = "edge"
)

// EdgePingSpec defines the desired state of EdgePing
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type EdgePingSpec struct {
	// +kubebuilder:validation:Required
	// +kubebuilder:validation:Enum=gateway;edgemesh;edge
	// +eda:ui:title="pingtype"
	PingType EdgePingType `json:"pingType"`
	// +kubebuilder:validation:Optional
	// +eda:ui:title="virtualnetwork"
	VirtualNetwork string `json:"virtualNetwork"`
	// +kubebuilder:validation:Optional
	// +eda:ui:title="destination"
	Destination string `json:"destination"`
	// +kubebuilder:validation:Optional
	// +eda:ui:title="vlanid"
	// +kubebuilder:validation:Maximum=65535
	VLANID int32 `json:"vlanID"`
	// +kubebuilder:validation:Optional
	// +eda:ui:title="interfaceresource"
	InterfaceResource string `json:"interfaceResource"`
}

func (s EdgePingSpec) String() string {
	spec_str := s.InterfaceResource
	if s.VLANID != 0 {
		spec_str = fmt.Sprintf("%s:%d", spec_str, s.VLANID)
	}
	return spec_str + " -> " + s.Destination
}

// EdgePingStatus defines the observed state of EdgePing
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type EdgePingStatus struct {
	// Id
	// +eda:ui:title="ID"
	Id int64 `json:"id,omitempty"`
	// Aggregate result of the Flow
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Result"
	Result string `json:"result"`
}

// EdgePing is the Schema for the edgepings API
// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=edgepings,scope=Namespaced
// +kubebuilder:printcolumn:name="ID",type=integer,JSONPath=".status.id"
// +kubebuilder:printcolumn:name="Result",type=string,JSONPath=".status.result"
// +kubebuilder:printcolumn:name="Age",type="date",JSONPath=".metadata.creationTimestamp"
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type EdgePing struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   EdgePingSpec   `json:"spec,omitempty"`
	Status EdgePingStatus `json:"status,omitempty"`
}

// EdgePingList contains a list of EdgePing
// +kubebuilder:object:root=true
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type EdgePingList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []EdgePing `json:"items"`
}

func init() {
	SchemeBuilder.Register(&EdgePing{}, &EdgePingList{})
}

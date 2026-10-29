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

var KVLANStateGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "VLANState"}

// VLANStateSpec defines the desired state of VLANState
// +kubebuilder:storageversion
type VLANStateSpec struct {
	// Single value between 0-4094 support, ranges supported in the format x-y,x-y, or the special keyword any or untagged or pool for auto allocation
	VLANID string `json:"vlanID"`
	// Node BridgeDomain name
	BridgeDomain               string         `json:"bridgeDomain"`
	BridgeDomainConfiguredName string         `json:"bridgeDomainConfiguredName"`
	Subinterfaces              []Subinterface `json:"subinterfaces"`
	Uplinks                    []Subinterface `json:"uplinks,omitempty"`
}

type Subinterface struct {
	// Node specific interface name
	NodeInterface string `json:"nodeInterface"`
	// Node specific subinterface name
	NodeSubinterface string `json:"nodeSubinterface,omitempty"`
	// Normalized interface name
	Interface string `json:"interface"`
	// Eda interface resource
	InterfaceResource string `json:"interfaceResource"`
	// Reference to Node object
	Node string `json:"node"`
	// Operating System of the Node
	OperatingSystem string `json:"operatingSystem,omitempty"`
	// vlan assigned to this subinterface
	VLANID string `json:"vlanID,omitempty"`
	// Index allocated to the subinterface on the associated interface for the given VLAN
	SubinterfaceIndex int64 `json:"subinterfaceIndex,omitempty"`
}

// VLANStateStatus defines the observed state of VLANState
// +kubebuilder:storageversion
type VLANStateStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=vlanstates,scope=Namespaced

// VLANState is the Schema for the vlanstates API
// +kubebuilder:storageversion
type VLANState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   VLANStateSpec   `json:"spec,omitempty"`
	Status VLANStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// VLANStateList contains a list of VLANState
// +kubebuilder:storageversion
type VLANStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []VLANState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&VLANState{}, &VLANStateList{})
}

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

var KIRBInterfaceStateGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "IRBInterfaceState"}

// IRBInterfaceStateSpec defines the desired state of IRBInterfaceState
// +kubebuilder:storageversion
type IRBInterfaceStateSpec struct {
	// Router the IRBInterface is attached to
	Router               string `json:"router"`
	RouterConfiguredName string `json:"routerConfiguredName"`
	// Router the IRBInterface is attached to
	BridgeDomain               string          `json:"bridgeDomain"`
	BridgeDomainConfiguredName string          `json:"bridgeDomainConfiguredName"`
	BFDEnabled                 bool            `json:"bfdEnabled,omitempty"`
	Interfaces                 []InterfaceInfo `json:"interfaces,omitempty"`
}

/*
// +eda:alarm=IRBInterfaceDown
name='IRBInterfaceDown-{metadata.name}',
severity='Critical',
kind='IRBInterfaceDown',
object_kind='IRBInterface',
object_name={metadata.name},
node={node},
description='This alarm is raised when a IRBInterface operational state is in the "down" state',
probable_cause='The IRBInterface will be "down" when the sub-interface associated with the IRBInterface is down',
remedial_action='Verify the operational state of the sub-interface created by the IRBInterface'
jspath=''
labels='localNode={node},IRBInterface={metadata.name}',
parent_alarm=''
*/

// IRBInterfaceStateStatus defines the observed state of IRBInterfaceState
// +kubebuilder:storageversion
type IRBInterfaceStateStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=irbinterfacestates,scope=Namespaced

// IRBInterfaceState is the Schema for the irbinterfacestates API
// +kubebuilder:storageversion
type IRBInterfaceState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   IRBInterfaceStateSpec   `json:"spec,omitempty"`
	Status IRBInterfaceStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// IRBInterfaceStateList contains a list of IRBInterfaceState
// +kubebuilder:storageversion
type IRBInterfaceStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []IRBInterfaceState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&IRBInterfaceState{}, &IRBInterfaceStateList{})
}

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

var KRoutedInterfaceStateGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "RoutedInterfaceState"}

// RoutedInterfaceStateSpec defines the desired state of RoutedInterfaceState
// +kubebuilder:storageversion
type RoutedInterfaceStateSpec struct {
	// Router the RoutedInterface is attached to
	Router               string         `json:"router"`
	RouterConfiguredName string         `json:"routerConfiguredName"`
	BFDEnabled           bool           `json:"bfdEnabled,omitempty"`
	Subinterfaces        []Subinterface `json:"subinterfaces"`
	// List of IPv4 addresses
	IPv4Addresses []InterfaceIPPrefix `json:"ipv4Addresses,omitempty"`
	// List of IPv6 addresses
	IPv6Addresses []InterfaceIPPrefix `json:"ipv6Addresses,omitempty"`
}

// RoutedInterfaceStateStatus defines the observed state of RoutedInterfaceState
// +kubebuilder:storageversion
type RoutedInterfaceStateStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

/*
// +eda:alarm=RoutedInterfaceDown
name='RoutedInterfaceDown-{metadata.name}',
severity='Critical',
kind='RoutedInterfaceDown',
object_kind='RoutedInterface',
object_name={metadata.name},
node={node},
description='This alarm is raised when a RoutedInterface operational state is in the "down" state',
probable_cause='The RoutedInterface will be "down" when the sub-interface associated with the RoutedInterface is down',
remedial_action='Verify the operational state of the sub-interface created by the RoutedInterface'
jspath=''
labels='localNode={node},RoutedInterface={metadata.name}',
parent_alarm='InterfaceDown-{name}'
*/

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routedinterfacestates,scope=Namespaced

// RoutedInterfaceState is the Schema for the routedinterfacestates API
// +kubebuilder:storageversion
type RoutedInterfaceState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RoutedInterfaceStateSpec   `json:"spec,omitempty"`
	Status RoutedInterfaceStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// RoutedInterfaceStateList contains a list of RoutedInterfaceState
// +kubebuilder:storageversion
type RoutedInterfaceStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []RoutedInterfaceState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&RoutedInterfaceState{}, &RoutedInterfaceStateList{})
}

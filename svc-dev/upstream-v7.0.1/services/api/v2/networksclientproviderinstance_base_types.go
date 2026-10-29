/*
Copyright 2026.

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
)

// NetworksClientProviderInstance is the Schema for the networksclientproviderinstances API.
// Instances are namespace-agnostic: they can be created in any namespace and target
// an EDA namespace via spec.namespace.
// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=networksclientproviderinstances,scope=Namespaced
type NetworksClientProviderInstance struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   NetworksClientProviderInstanceSpec   `json:"spec,omitempty"`
	Status NetworksClientProviderInstanceStatus `json:"status,omitempty"`
}

// NetworksClientProviderInstanceList contains a list of NetworksClientProviderInstance
// +kubebuilder:object:root=true
type NetworksClientProviderInstanceList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`

	Items []NetworksClientProviderInstance `json:"items"`
}

func init() {
	SchemeBuilder.Register(&NetworksClientProviderInstance{}, &NetworksClientProviderInstanceList{})
}

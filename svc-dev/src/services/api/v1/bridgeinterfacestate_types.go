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

package v1

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

// BridgeInterfaceStateSpec defines the desired state of BridgeInterfaceState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeInterfaceStateSpec struct {
	// Node BridgeDomain name
	BridgeDomain               string         `json:"bridgeDomain"`
	BridgeDomainConfiguredName string         `json:"bridgeDomainConfiguredName"`
	SubInterfaces              []SubInterface `json:"subInterfaces"`
	Uplinks                    []SubInterface `json:"uplinks,omitempty"`
}

type BridgeInterfaceStateStatus struct{}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=bridgeinterfacestates,scope=Namespaced

// BridgeInterfaceState is the Schema for the bridgeinterfacestates API
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeInterfaceState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   BridgeInterfaceStateSpec   `json:"spec,omitempty"`
	Status BridgeInterfaceStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// BridgeInterfaceStateList contains a list of BridgeInterfaceState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeInterfaceStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []BridgeInterfaceState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&BridgeInterfaceState{}, &BridgeInterfaceStateList{})
}

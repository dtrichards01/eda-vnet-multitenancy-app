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

// VirtualNetworkStateSpec defines the desired state of VirtualNetworkState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetworkStateSpec struct {
	// List of Routers created by the VNET
	Routers []string `json:"routers,omitempty"`
	// List of BridgeDomains created by the VNET
	BridgeDomains []string `json:"bridgeDomains,omitempty"`
	// List of RoutedInterface created by the VNET
	RoutedInterfaces []string `json:"routedInterfaces,omitempty"`
	// List of IRBInterfaces created by the VNET
	IRBInterfaces []string `json:"irbInterfaces,omitempty"`
	// List of VLANs created by the VNET
	VLANs []string `json:"vlans,omitempty"`
	// List of Bridgeinterfaces created by the VNET
	BridgeInterfaces []string `json:"bridgeInterfaces,omitempty"`
	// List of BGPPeers created by the VNET
	BGPPeers []string `json:"bgpPeers,omitempty"`
	// List of OSPFInstances created by the VNET
	OSPFInstances []OSPFInstanceInfo `json:"ospfInstances,omitempty"`
}

// VirtualNetworkStateStatus defines the observed state of VirtualNetworkState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetworkStateStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=virtualnetworkstates,scope=Namespaced

// VirtualNetworkState is the Schema for the virtualnetworkstates API
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetworkState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   VirtualNetworkStateSpec   `json:"spec,omitempty"`
	Status VirtualNetworkStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// VirtualNetworkStateList contains a list of VirtualNetworkState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetworkStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []VirtualNetworkState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&VirtualNetworkState{}, &VirtualNetworkStateList{})
}

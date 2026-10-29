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

package v1alpha1

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

// BridgeDomainDeploymentSpec defines the desired state of BridgeDomainDeployment
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainDeploymentSpec struct {
	// Reference to a BridgeDomain
	BridgeDomain string `json:"bridgeDomain"`
	// Reference to a Node on which to push the BridgeDomain
	Node string `json:"node"`
	// Specifies the Type of BridgeDomain to be deployed
	// +kubebuilder:validation:Enum=SIMPLE;DEFAULT
	// +kubebuilder:default="DEFAULT"
	Type string `json:"type"`
}

// BridgeDomainDeploymentStatus defines the observed state of BridgeDomainDeployment
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainDeploymentStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=bridgedomaindeployments,scope=Namespaced
// BridgeDomainDeployment is the Schema for the bridgedomaindeployments API
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainDeployment struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   BridgeDomainDeploymentSpec   `json:"spec,omitempty"`
	Status BridgeDomainDeploymentStatus `json:"status,omitempty"`
}

// +kubebuilder:object:root=true
// BridgeDomainDeploymentList contains a list of BridgeDomainDeployment
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainDeploymentList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []BridgeDomainDeployment `json:"items"`
}

func init() {
	SchemeBuilder.Register(&BridgeDomainDeployment{}, &BridgeDomainDeploymentList{})
}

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

var KRouterDeploymentGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "RouterDeployment"}

// RouterDeploymentSpec defines the desired state of RouterDeployment
// +kubebuilder:storageversion
type RouterDeploymentSpec struct {
	// Reference to a Router
	Router string `json:"router"`
	// Reference to a Node on which to push the Router
	Node string `json:"node"`
}

// RouterDeploymentStatus defines the observed state of RouterDeployment
// +kubebuilder:storageversion
type RouterDeploymentStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routerdeployments,scope=Namespaced

// RouterDeployment is the Schema for the routerdeployments API
// +kubebuilder:storageversion
type RouterDeployment struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RouterDeploymentSpec   `json:"spec,omitempty"`
	Status RouterDeploymentStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// RouterDeploymentList contains a list of RouterDeployment
// +kubebuilder:storageversion
type RouterDeploymentList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []RouterDeployment `json:"items"`
}

func init() {
	SchemeBuilder.Register(&RouterDeployment{}, &RouterDeploymentList{})
}

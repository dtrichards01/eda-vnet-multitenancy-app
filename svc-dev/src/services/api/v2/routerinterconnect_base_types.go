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
	"k8s.io/apimachinery/pkg/runtime/schema"
)

var KRouterInterconnectGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "RouterInterconnect"}

// RouterInterconnect is the Schema for the routerinterconnects API
// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routerinterconnects,scope=Namespaced
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// +kubebuilder:storageversion
type RouterInterconnect struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RouterInterconnectSpec   `json:"spec,omitempty"`
	Status RouterInterconnectStatus `json:"status,omitempty"`
}

// RouterInterconnectList contains a list of RouterInterconnect
// +kubebuilder:object:root=true
// +kubebuilder:storageversion
type RouterInterconnectList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []RouterInterconnect `json:"items"`
}

func init() {
	SchemeBuilder.Register(&RouterInterconnect{}, &RouterInterconnectList{})
}

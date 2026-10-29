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

var KRouterInterconnectStateGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "RouterInterconnectState"}

// RouterInterconnectState is the Schema for the routerinterconnectstates API
// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routerinterconnectstates,scope=Namespaced
type RouterInterconnectState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RouterInterconnectStateSpec   `json:"spec,omitempty"`
	Status RouterInterconnectStateStatus `json:"status,omitempty"`
}

// RouterInterconnectStateList contains a list of RouterInterconnectState
// +kubebuilder:object:root=true
type RouterInterconnectStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []RouterInterconnectState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&RouterInterconnectState{}, &RouterInterconnectStateList{})
}

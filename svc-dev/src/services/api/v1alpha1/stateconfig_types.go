/*
Copyright 2022.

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

// EDIT THIS FILE!  THIS IS SCAFFOLDING FOR YOU TO OWN!
// NOTE: json tags are required.  Any new fields you add must have json tags for the fields to be serialized.

type StateConfigSpec struct {
	// +kubebuilder:validation:Required
	Configs []StateConfigTuple `json:"configs"`
}

type StateConfigStatus struct {
}

type StateConfigTuple struct {
	Path   string `json:"path"`
	Config string `json:"config,omitempty"`
}

//+kubebuilder:object:root=true
//+kubebuilder:subresource:status

// StateConfig is the Schema for the StateConfigs API
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type StateConfig struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`
	Spec              StateConfigSpec   `json:"spec"`
	Status            StateConfigStatus `json:"status,omitempty"`
}

// +kubebuilder:object:root=true
// StateConfigList contains a list of StateConfig
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type StateConfigList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []StateConfig `json:"items"`
}

func init() {
	SchemeBuilder.Register(&StateConfig{}, &StateConfigList{})
}

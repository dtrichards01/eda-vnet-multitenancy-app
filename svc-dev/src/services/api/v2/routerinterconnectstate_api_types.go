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

// RouterInterconnectStateSpec defines the desired state of RouterInterconnectState
type RouterInterconnectStateSpec struct {
	// Reference to the Router instance to interconnect.
	RouterRef RouterRef `json:"routerRef"`
	// Nodes is the list of nodes in the interconnect state.
	Nodes []InterconnectStateNode `json:"nodes,omitempty"`
}

// RouterInterconnectStateStatus defines the observed state of RouterInterconnectState
type RouterInterconnectStateStatus struct {
}

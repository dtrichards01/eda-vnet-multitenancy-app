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

// BridgeDomainInterconnectStateNode represents a node in the interconnect state.
type InterconnectStateNode struct {
	// Name is the name of the node.
	Name string `json:"name"`
	// OperatingSystem is the operating system of the node.
	OperatingSystem string `json:"operatingSystem"`
}

// BridgeDomainInterconnectStateSpec defines the desired state of BridgeDomainInterconnectState
type BridgeDomainInterconnectStateSpec struct {
	// Reference to the BridgeDomain instance to interconnect.
	BridgeDomainRef BridgeDomainRef `json:"bridgeDomainRef"`
	// Nodes is the list of nodes in the interconnect state.
	Nodes []InterconnectStateNode `json:"nodes,omitempty"`
}

// BridgeDomainInterconnectStateStatus defines the observed state of BridgeDomainInterconnectState
type BridgeDomainInterconnectStateStatus struct {
}

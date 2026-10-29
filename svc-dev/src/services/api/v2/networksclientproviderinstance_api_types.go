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

// Definition of one instance of the Network Client Provider.
// One Instance is always tied to a single Namespace to monitor.
type NetworksClientProviderInstanceSpec struct {
	// The Namespace this Instance will monitor and collect Client information for.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Namespace"
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"namespaces"}`
	// +eda:ui:orderpriority=100
	Namespace string `json:"namespace"`

	// Adjust the confidence level reported by this provider
	// for uncertain data, such as cross-referenced IP address information.
	// The base cross-table borrow confidence is 80%; this offset is added to it,
	// allowing operators to tune the reported confidence for their environment.
	// The resulting confidence is clamped to the range [0, 100].
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Minimum=-80
	// +kubebuilder:validation:Maximum=80
	// +kubebuilder:default=0
	// +eda:ui:title="Confidence Level Offset"
	// +eda:ui:summary="Adjust the confidence level reported by this provider for derived data."
	// +eda:ui:description="The base cross-source borrow confidence is 80%, this offset is added to it.\n When the environment requires it, this can be used to tune the confidence levels.\nThe resulting confidence is clamped to the range [0, 100]."
	// +eda:ui:advanced=true
	// +eda:ui:orderpriority=200
	ConfidenceLevelOffset int `json:"confidenceLevelOffset,omitempty"`
}

// Status of this Networks Client Provider instance.
type NetworksClientProviderInstanceStatus struct {
	// Reports whether the provider is running and discovering clients.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Enum=Pending;Operational;Error
	// +eda:ui:title="Operational Status"
	// +eda:ui:description="The following enum values are available\n - `Pending`: the provider has been created but has not yet completed its startup scan\n - `Operational`: the provider has completed startup and is actively discovering clients\n - `Error`: the provider encountered a fatal error; see Error Message for details"
	// +eda:ui:orderpriority=300
	OperationalStatus string `json:"operationalStatus,omitempty"`

	// ErrorMessage contains a human-readable description of the last error when
	// OperationalStatus is Error. Empty when the provider is Pending or Operational.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Error Message"
	// +eda:ui:visibleif=`status.operationalStatus === "Error"`
	// +eda:ui:orderpriority=400
	ErrorMessage string `json:"errorMessage,omitempty"`
}

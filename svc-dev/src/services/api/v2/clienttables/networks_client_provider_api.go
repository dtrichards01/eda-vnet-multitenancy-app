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

// Package clienttables contains the Go type definitions that are serialized to
// JSON blobs and embedded in ClientTable and ClientProvider CRs.
//
// This file defines the field schema contributed by the `networks` ClientProvider.
// Future versions of edabuilder will scaffold these files via:
//
//	edabuilder create clientProvider --tableName networks --name networks
package clienttables

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

// NetworksClientProviderSpec defines the fields written by the `networks`
// Client Provider into each entry under its provider sub-key:
//
//	.<ns>.clientTables.networks.<mac>.<ip>.<bridgedomain>.<router>.provider-networks
type NetworksClientProviderSpec struct {
	// +kubebuilder:validation:Schemaless
	metav1.TypeMeta `json:",inline,omitempty"`
	// +kubebuilder:validation:Schemaless
	metav1.ObjectMeta `json:"metadata,omitempty"`

	// The provider attachment unique identity. It is a UUID v5 from node, node-local
	// subinterface, mac, ip.
	// +kubebuilder:validation:Required
	// +kubebuilder:validation:Format=uuid
	// +eda:ui:title="UUID"
	// +eda:ui:visible=false
	UUID string `json:"uuid"`

	// The name of the hardware Node on which this endpoint is learned.
	// +kubebuilder:validation:Required
	// +eda:clientprovider:normalized
	// +eda:ui:title="Node"
	Node string `json:"node"`

	// The normalized EDA interface name where this endpoint is
	// learned.
	// +kubebuilder:validation:Required
	// +eda:clientprovider:normalized
	// +eda:ui:title="Node Interface"
	NodeInterface string `json:"interface"`

	// The subinterface index on the node where this endpoint
	// is learned (e.g. "100" for ethernet-1/3.100).
	// +kubebuilder:validation:Required
	// +eda:clientprovider:normalized
	// +eda:ui:title="Node Subinterface"
	NodeSubinterface string `json:"nodeSubinterface"`

	// The VLAN ID associated with the subinterface where this endpoint
	// is learned.
	// +kubebuilder:validation:Optional
	// +eda:clientprovider:normalized
	// +eda:ui:title="VLAN"
	Vlan string `json:"vlan,omitempty"`

	// The EDA interface resource name associated with the
	// interface where this endpoint is learned.
	// +kubebuilder:validation:Optional
	// +eda:clientprovider:normalized
	// +eda:ui:title="Interface Ref"
	InterfaceRef string `json:"interfaceRef,omitempty"`

	// ConfidenceLevels holds the per-field confidence percentages for this entry.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Confidence Levels"
	ConfidenceLevels NetworksProviderConfidenceLevels `json:"confidenceLevels,omitempty"`
}

// Captures the confidence percentage per field
// for a single provider entry.
type NetworksProviderConfidenceLevels struct {
	// Node confidence.
	// +eda:ui:title="Node"
	Node int `json:"node,omitempty"`
	// NodeInterface confidence.
	// +eda:ui:title="Node Interface"
	NodeInterface int `json:"interface,omitempty"`
	// NodeSubinterface confidence.
	// +eda:ui:title="Node Subinterface"
	NodeSubinterface int `json:"nodeSubinterface,omitempty"`
	// Vlan confidence.
	// +eda:ui:title="VLAN"
	Vlan int `json:"vlan,omitempty"`
	// InterfaceRef confidence.
	// +eda:ui:title="Interface Ref"
	InterfaceRef int `json:"interfaceRef,omitempty"`
}

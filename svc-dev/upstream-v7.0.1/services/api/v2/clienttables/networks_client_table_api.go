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
// JSON blobs and embedded in ClientTable and ClientProvider CRs. These files are
// the source of truth for the schema of the Unified Client Table and the fields
// contributed by each provider. They are processed by `edabuilder generate` to
// produce CR YAML files under crs/.
//
// This file defines the key schema for the `networks` ClientTable CR.
// Future versions of edabuilder will scaffold these files via:
//
//	edabuilder create clientTable --name networks
package clienttables

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

// NetworksClientTableSpec defines the correlation keys for the `networks`
// Unified Client Table. Every entry in the table is addressed by the combination
// of these four keys. A provider must supply MAC, IP, and BridgeDomain|Router before it
// may write an entry; Router is optional and is left as an empty string for
// L2-only clients that have no IRB/IP-VRF association.
//
// The embedded TypeMeta/ObjectMeta follow the Client Engine scaffold contract:
// they are emitted by `edabuilder generate` as the `metadata` property of the
// keys JSON blob embedded in the `networks` ClientTable CR.
type NetworksClientTableSpec struct {
	// +kubebuilder:validation:Schemaless
	metav1.TypeMeta `json:",inline,omitempty"`
	// +kubebuilder:validation:Schemaless
	metav1.ObjectMeta `json:"metadata,omitempty"`

	// The MAC address of the discovered client.
	// Formatting is in lower case.
	// +kubebuilder:validation:Required
	// +eda:ui:orderpriority=1
	// +eda:ui:title="MAC"
	Mac string `json:"mac"`

	// The IP address of the discovered client.
	// +kubebuilder:validation:Required
	// +eda:ui:orderpriority=2
	// +eda:ui:title="IP"
	IP string `json:"ip"`

	// The EDA BridgeDomain aka network-instance on which this endpoint
	// is learned.
	// Note that either BridgeDomain or Router are mandatory.
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=3
	// +eda:ui:title="Bridge Domain"
	BridgeDomain string `json:"bridgeDomain"`

	// The IP Router aka VRF associated with this endpoint via an IRB
	// interface. Empty string for L2-only clients.
	// Note that either BridgeDomain or Router are mandatory.
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=4
	// +eda:ui:title="Router"
	Router string `json:"router,omitempty"`
}

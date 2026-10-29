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

// BridgeDomainInterconnectSpec defines the desired state of BridgeDomainInterconnect
// +kubebuilder:storageversion
type BridgeDomainInterconnectSpec struct {
	// Reference to the BridgeDomain instance to interconnect.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Bridge Domain Reference"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	BridgeDomainRef BridgeDomainRef `json:"bridgeDomainRef"`
	// List of nodes (gateways) on which to configure the BridgeDomainInterconnect.
	// +kubebuilder:validation:Optional
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1000
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"toponodes"}`
	// +eda:ui:title="Nodes"
	// +eda:ui:singlelinegroup="Nodes"
	// +listType=set
	Nodes []string `json:"nodes,omitempty"`
	// Label selector to select nodes on which to configure the BridgeDomainInterconnect.
	// +kubebuilder:validation:Optional
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1000
	// +eda:ui:title="Node Selector"
	// +eda:ui:format="labelselector"
	// +eda:ui:singlelinegroup="Nodes"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"core.eda.nokia.com","kind":"TopoNode"}`
	// +listType=set
	NodeSelectors []string `json:"nodeSelectors,omitempty"`
	// Additional BGP Service Instance parameters related to the primary BGP service Instance. Required when redundant DCGWs are used.
	// +eda:ui:title="Primary BGP service Instance"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +eda:ui:presencedefault=true
	// +kubebuilder:validation:Optional
	PrimaryBGPInstance *PrimaryBridgeDomainBGPServiceInstance `json:"primaryBGPInstance,omitempty"`
	// BGP Service Instance parameters for the Interconnect.
	// +eda:ui:title="Interconnect BGP Instance"
	// +eda:ui:orderpriority=4000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	InterconnectBGPInstance BridgeDomainInterconnectBGPServiceInstance `json:"interconnectBGPInstance"`
}

type BridgeDomainRef struct {
	// Name of the BridgeDomain instance.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Bridge Domain Name"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"condition":"!isSet(\"self.namespace\")","group":"services.eda.nokia.com", "kind":"BridgeDomain"}`
	// +eda:ui:autocomplete=`{"condition":"isSet(\"self.namespace\")","group":"services.eda.nokia.com", "kind":"BridgeDomain", "namespace-expression":"self.namespace"}`
	// +eda:ui:singlelinegroup="BridgeDomain"
	Name string `json:"name"`
	// Namespace of the BridgeDomain instance, if different from the referencing BridgeDomainInterconnect namespace.
	// +eda:ui:title="Bridge Domain Namespace"
	// +eda:ui:orderpriority=1100
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"type":"namespace", "include-base":false}`
	// +eda:ui:singlelinegroup="BridgeDomain"
	// +kubebuilder:validation:Optional
	Namespace string `json:"namespace,omitempty"`
}

// BridgeDomainInterconnectBGPServiceInstance defines Bridge Domain Interconnect service instance parameters.
// +kubebuilder:storageversion
type BridgeDomainInterconnectBGPServiceInstance struct {
	// Control plane protocol used for the service instance.
	// +kubebuilder:validation:Enum=EVPN
	// +eda:ui:title="Control Plane"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ControlPlaneEncapsulation"
	// +kubebuilder:validation:Optional
	// +kubebuilder:default=EVPN
	ControlPlane string `json:"controlPlane,omitempty"`
	// Encapsulation type used for the service instance.
	// +kubebuilder:validation:Enum=VXLAN;MPLS
	// +eda:ui:title="Encapsulation"
	// +eda:ui:orderpriority=1500
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ControlPlaneEncapsulation"
	// +kubebuilder:validation:Required
	Encapsulation string `json:"encapsulation"`
	// Route Distinguisher for the Interconnect service instance. Required when redundant DCGWs are used.
	// +optional
	// +eda:ui:title="Interconnect Route Distinguisher"
	// +eda:ui:orderpriority=5000
	// +eda:ui:columnspan=2
	// +eda:ui:presencedefault=true
	RouteDistinguisher *BDIRouteDistinguisher `json:"routeDistinguisher,omitempty"`
	// Import route target in 'target:N:N' format. One of ImportTarget or ImportPolicy must be specified.
	// +kubebuilder:validation:Pattern=^target.*$
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:orderpriority=7000
	// +eda:ui:title="Import Target"
	ImportTarget string `json:"importTarget,omitempty"`
	// Export route target in 'target:N:N' format. One of ExportTarget or ExportPolicy must be specified.
	// +kubebuilder:validation:Pattern=^target.*$
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:orderpriority=7000
	// +eda:ui:title="Export Target"
	ExportTarget string `json:"exportTarget,omitempty"`
	// Reference to a Policy CR that will be used to import routes.
	// +eda:ui:title="Import Policy"
	// +eda:ui:orderpriority=8000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="importexportpolicy"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	ImportPolicy string `json:"importPolicy,omitempty"`
	// Reference to a Policy CR that will be used to export routes.
	// +eda:ui:title="Export Policy"
	// +eda:ui:orderpriority=8000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="importexportpolicy"
	// +eda:ui:autocomplete=`{"group":"routingpolicies.eda.nokia.com", "resource":"policys"}`
	ExportPolicy string `json:"exportPolicy,omitempty"`
	// Required for EVPN control plane on SRLinux. Can also be used to auto-derive RDs.
	// +eda:ui:columnspan=2
	// +eda:ui:title="EVI"
	// +eda:ui:orderpriority=5500
	EVI int64 `json:"evi,omitempty"`
	// MPLS encapsulation options. Only applicable if MPLS encapsulation is used.
	// +eda:ui:title="MPLS Options"
	// +eda:ui:orderpriority=8000
	// +kubebuilder:validation:Optional
	MPLS *BridgeDomainInterconnectMPLSOptions `json:"mpls,omitempty"`
	// VXLAN encapsulation options. Only applicable if VXLAN encapsulation is used.
	// +eda:ui:title="VXLAN Options"
	// +eda:ui:orderpriority=9000
	// +kubebuilder:validation:Optional
	VXLAN *BridgeDomainInterconnectVXLANOptions `json:"vxlan,omitempty"`
}

type PrimaryBridgeDomainBGPServiceInstance struct {
	// Route Distinguisher for the service instance. Required when redundant DCGWs are used.
	// +eda:ui:title="Route Distinguisher"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	RouteDistinguisher *BDIRouteDistinguisher `json:"routeDistinguisher,omitempty"`
}

type BDIRouteDistinguisher struct {
	// Administrator part of the route distinguisher. Use a 4-byte dotted quad notation (e.g. 1.2.3.4), or `Auto` keyword to use a system IP.
	// +optional
	// +eda:ui:summary="Administrator part of the route distinguisher"
	// +eda:ui:description="Administrator part of the route distinguisher <br>4-byte dotted quad notation (e.g. 1.2.3.4), or `Auto` keyword to use a system IP (or the first DCGW node's system IP if multiple DCGWs are selected)"
	// +eda:ui:title="Administrator"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="RouteDistinguisher"
	// +kubebuilder:validation:Pattern=`^(Auto|(([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])\.){3}([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5]))$`
	// +kubebuilder:default="Auto"
	Administrator string `json:"administrator,omitempty"`
	// Assigned number part of the route distinguisher. Use a 2-byte integer (e.g. 12345), or `Auto` to use the corresponding EVI or pool (if specified in the assignedNumberPool).
	// +optional
	// +eda:ui:summary="Assigned number part of the route distinguisher"
	// +eda:ui:description="Assigned number part of the route distinguisher <br>2-byte integer (e.g. 12345), or `Auto` to use the corresponding EVI or pool (if specified in the assignedNumberPool)."
	// +eda:ui:title="Assigned Number"
	// +eda:ui:orderpriority=2000
	// +eda:ui:singlelinegroup="RouteDistinguisher"
	// +eda:ui:columnspan=1
	// +kubebuilder:validation:Pattern=`^(Auto|0|[1-9][0-9]{0,3}|[1-5][0-9]{4}|6[0-4][0-9]{3}|65[0-4][0-9]{2}|655[0-2][0-9]|6553[0-5])$`
	// +kubebuilder:default="Auto"
	AssignedNumber string `json:"assignedNumber,omitempty"`
	// Reference to a pool to use for the Assigned Number allocation. Takes precedence over assignedNumber.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:MinLength=1
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=4000
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	// +eda:ui:title="RD Pool"
	// +eda:ui:singlelinegroup="RouteDistinguisher"
	// +eda:ui:columnspan=2
	AssignedNumberPool string `json:"assignedNumberPool,omitempty"`
}

type BridgeDomainInterconnectMPLSOptions struct {
	// Allowed tunnel types for MPLS transport.
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=5000
	// +eda:ui:title="Allowed Tunnel Types"
	// +listType=set
	AllowedTunnelTypes []TunnelType `json:"allowedTunnelTypes,omitempty"`
	// Enable or disable the use of control word. Applicable only to EVPNMPLS service Type.
	// +eda:ui:title="Enable Control Word"
	// +eda:ui:orderpriority=6000
	// +kubebuilder:validation:Optional
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ControlWord *bool `json:"controlWord,omitempty"`
}

type BridgeDomainInterconnectVXLANOptions struct {
	// VNI for the service instance.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=16777215
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=5000
	// +eda:ui:title="VNI"
	VNI int32 `json:"vni,omitempty"`
	// Reference to tunnel index allocation pool.
	// +kubebuilder:default="tunnel-index-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=8000
	// +eda:ui:title="Tunnel Index Pool"
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	TunnelIndexPool string `json:"tunnelIndexPool,omitempty"`
}

// BridgeDomainInterconnectStatus defines the observed state of BridgeDomainInterconnect
// +kubebuilder:storageversion
type BridgeDomainInterconnectStatus struct {
	// Indicates the health score of the BridgeDomainInterconnect.
	// +eda:ui:title="Health Score"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`
	// Explains the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`
	// Operational state of the BridgeDomainInterconnect.
	// +eda:ui:title="Operational State"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`
	// Timestamp of the last state change.
	// +eda:ui:title="Last Change"
	// +eda:ui:format="date-time"
	LastChangeTime string `json:"lastChangeTime,omitempty"`
	// List of nodes on which the BridgeDomainInterconnect is deployed.
	// +eda:ui:title="Nodes"
	Nodes []string `json:"nodes,omitempty"`
}

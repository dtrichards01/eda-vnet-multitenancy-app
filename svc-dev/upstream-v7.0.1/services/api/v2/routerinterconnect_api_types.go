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

// RouterInterconnectSpec allows to configure a RouterInterconnect instance.
// +kubebuilder:storageversion
type RouterInterconnectSpec struct {
	// Reference to the Router instance to interconnect.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Router Reference"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	RouterRef RouterRef `json:"routerRef"`
	// List of nodes (gateways) on which to configure the RouterInterconnect.
	// +kubebuilder:validation:Optional
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"toponodes"}`
	// +eda:ui:title="Nodes"
	// +listType=set
	Nodes []string `json:"nodes,omitempty"`
	// Label selector to select nodes on which to configure the RouterInterconnect.
	// +kubebuilder:validation:Optional
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=200
	// +eda:ui:title="Node Selector"
	// +eda:ui:format="labelselector"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"core.eda.nokia.com","kind":"TopoNode"}`
	// +listType=set
	NodeSelectors []string `json:"nodeSelectors,omitempty"`
	// BGP Service Instance parameters for the Interconnect.
	// +eda:ui:title="Interconnect BGP Instance"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	InterconnectBGPInstance RouterInterconnectBGPServiceInstance `json:"interconnectBGPInstance"`
	// Additional BGP Service Instance parameters related to the primary service instance (configured in the referenced Router).
	// +eda:ui:title="Primary BGP Instance"
	// +eda:ui:orderpriority=4000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	PrimaryBGPInstance *PrimaryBGPServiceInstance `json:"primaryBGPInstance,omitempty"`
}

type PrimaryBGPServiceInstance struct {
	// D-PATH Domain ID used for the service instance.
	// +eda:ui:title="Domain ID"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	DomainId string `json:"domainId,omitempty"`
}

type RouterRef struct {
	// Name of the Router instance.
	// +kubebuilder:validation:Required
	// +eda:ui:title="Router Name"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"condition":"!isSet(\"self.namespace\")","group":"services.eda.nokia.com", "kind":"Router"}`
	// +eda:ui:autocomplete=`{"condition":"isSet(\"self.namespace\")","group":"services.eda.nokia.com", "kind":"Router", "namespace-expression":"self.namespace"}`
	Name string `json:"name"`
	// Namespace of the Router instance, if different from the referencing RouterInterconnect namespace.
	// +eda:ui:title="Router Namespace"
	// +eda:ui:orderpriority=1100
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"type":"namespace", "include-base":false}`
	// +kubebuilder:validation:Optional
	Namespace string `json:"namespace,omitempty"`
}

// RouterInterconnectBGPServiceInstance defines Router service instance parameters.
// +kubebuilder:storageversion
type RouterInterconnectBGPServiceInstance struct {
	// Control plane protocol used for the service instance.
	// +kubebuilder:validation:Enum=EVPN;IPVPN
	// +eda:ui:title="Control Plane"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	ControlPlane string `json:"controlPlane"`
	// Encapsulation type used for the service instance.
	// +kubebuilder:validation:Enum=VXLAN;MPLS
	// +eda:ui:title="Encapsulation"
	// +eda:ui:orderpriority=1500
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	Encapsulation string `json:"encapsulation"`
	// D-PATH Domain ID used for the service instance.
	// +eda:ui:title="Domain ID"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	DomainId string `json:"domainId,omitempty"`
	// Route Distinguisher for the service instance.
	// +eda:ui:title="Route Distinguisher"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	RouteDistinguisher RTIRouteDistinguisher `json:"routeDistinguisher"`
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
	// Optional for IPVPN (can be used to auto-derive RTs), required for EVPN control plane on SRLinux.
	// +eda:ui:columnspan=2
	// +eda:ui:title="EVI"
	// +eda:ui:orderpriority=5500
	EVI int64 `json:"evi,omitempty"`
	// MPLS encapsulation options. Only applicable if MPLS encapsulation is used.
	// +eda:ui:title="MPLS Options"
	// +eda:ui:orderpriority=5000
	// +kubebuilder:validation:Optional
	MPLS *RouterInterconnectMPLSOptions `json:"mpls,omitempty"`
	// VXLAN encapsulation options. Only applicable if VXLAN encapsulation is used.
	// +eda:ui:title="VXLAN Options"
	// +eda:ui:orderpriority=6000
	// +kubebuilder:validation:Optional
	VXLAN *RouterInterconnectVXLANOptions `json:"vxlan,omitempty"`
}

type RTIRouteDistinguisher struct {
	// Route distinguisher type. Defaults to the NOS-generated RD if not specified.
	// +eda:ui:title="RD Type"
	// +eda:ui:orderpriority=1000
	// +kubebuilder:validation:Enum="Type 0";"Type 1";"Type 2"
	// +kubebuilder:validation:Optional
	Type string `json:"type,omitempty"`
	// Assigned number part of the route distinguisher, if configured manually (alternatively can be allocated from a pool using the RDPool field).
	// +eda:ui:title="Assigned Number"
	// +optional
	// +eda:ui:orderpriority=3000
	AssignedNumber string `json:"assignedNumber,omitempty"`
	// Reference to a pool to use for the Assigned Number allocation.
	// +kubebuilder:validation:Optional
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=2000
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	// +eda:ui:title="RD Pool"
	RDPool string `json:"rdPool,omitempty"`
}

type RouterInterconnectMPLSOptions struct {
	// Allowed tunnel types for MPLS transport.
	// +kubebuilder:validation:Optional
	// +eda:ui:orderpriority=5000
	// +eda:ui:title="Allowed Tunnel Types"
	// +listType=set
	AllowedTunnelTypes []TunnelType `json:"allowedTunnelTypes,omitempty"`
}

type RouterInterconnectVXLANOptions struct {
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

// RouterInterconnectStatus defines the observed state of RouterInterconnect
// +kubebuilder:storageversion
type RouterInterconnectStatus struct {
	// Indicates the health score of the RouterInterconnect.
	// +eda:ui:title="Health Score"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`
	// Explains the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`
	// Operational state of the RouterInterconnect.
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
	// List of nodes on which the RouterInterconnect is deployed.
	// +eda:ui:title="Nodes"
	Nodes []string `json:"nodes,omitempty"`
}

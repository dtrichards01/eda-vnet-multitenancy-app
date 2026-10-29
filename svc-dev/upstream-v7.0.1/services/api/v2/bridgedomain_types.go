/*
Copyright 2023.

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

var KBridgeDomainGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "BridgeDomain"}

// The BridgeDomain enables the configuration and management of Layer 2 virtual networks. It includes settings for VNI, EVI, route targets for import and export, and tunnel index allocation. Additionally, the specification allows for advanced features such as MAC address table limits, aging, Proxy ARP and detection of MAC and IP duplication.
// +kubebuilder:storageversion
type BridgeDomainSpec struct {
	// The name of the BridgeDomain to configure on the device.
	// +kubebuilder:validation:Optional
	// +eda:ui:title="Configured Name"
	// +eda:ui:visibleif=false
	ConfiguredName string `json:"configuredName,omitempty"`

	// Select the type of BridgeDomain.  Simple doesn't include any overlay control plane or dataplane properties (EVPN/VXLAN). EVPNVXLAN includes the properties needed to provision this BridgeDomain over an IP Fabric.
	// +kubebuilder:validation:Enum=Simple;EVPNVXLAN;EVPNMPLS
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=50
	// +eda:ui:title="Type"
	// +kubebuilder:default="EVPNVXLAN"
	Type string `json:"type,omitempty"`

	// Encapsulation-specific options (such as MPLS tunneling options).
	// +eda:ui:title="Encapsulation Options"
	// +eda:ui:orderpriority=60
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	// +kubebuilder:default={"vxlan":{"vniPool":"vni-pool", "tunnelIndexPool":"tunnel-index-pool"}}
	EncapOptions *BridgeDomainEncapOptions `json:"encapOptions,omitempty"`

	// The description of the BridgeDomain.
	// +eda:ui:title="Description"
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=75
	// +eda:ui:singlelinegroup="Description"
	// +kubebuilder:validation:Optional
	Description string `json:"description,omitempty"`

	// EVI to use for this BridgeDomain, can be optionally left blank to have it automatically allocated using the EVI Pool.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=65535
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="EVI"
	// +eda:ui:title="EVI"
	// +eda:ui:orderpriority=200
	EVI int32 `json:"evi,omitempty"`

	// Reference to an EVI pool to use for allocations if EVI is left blank.
	// +kubebuilder:default="evi-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="EVI"
	// +eda:ui:title="EVI Allocation Pool"
	// +eda:ui:orderpriority=200
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	EVIPool string `json:"eviPool,omitempty"`

	// Import route target in 'target:N:N' format, if not specified, the default value taken as "target:1:<evi>".
	// +kubebuilder:validation:Pattern=^target.*$
	// +eda:ui:columnspan=2
	// +eda:ui:category="ImportExport"
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:orderpriority=300
	// +eda:ui:title="Import Target"
	ImportTarget string `json:"importTarget,omitempty"`

	// Export route target in 'target:N:N' format, if not specified, the default value taken as "target:1:<evi>".
	// +kubebuilder:validation:Pattern=^target.*$
	// +eda:ui:columnspan=2
	// +eda:ui:category="ImportExport"
	// +eda:ui:singlelinegroup="ImportExport"
	// +eda:ui:orderpriority=300
	// +eda:ui:title="Export Target"
	ExportTarget string `json:"exportTarget,omitempty"`

	// Sets the maximum number of MAC entries accepted in the bridge table.
	// +eda:ui:title="MAC Limit"
	// +eda:ui:singlelinegroup="MACLimitAging"
	// +eda:ui:orderpriority=1100
	// +eda:ui:columnspan=2
	// +eda:ui:visibleif=`self.macLearning != false`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Minimum=1
	MACLimit int64 `json:"macLimit,omitempty"`

	// Enables / Disabled Proxy ARP / Proxy ND.
	// +eda:ui:title="L2 Proxy ARP/ND"
	L2ProxyARPND L2ProxyARPND `json:"l2proxyARPND,omitempty"`

	// Enable or disable MAC duplication detection and resolution mechanisms.
	// +eda:ui:orderpriority=1500
	// +eda:ui:title="MAC Duplication Detection"
	// +eda:ui:visibleif=`self.macLearning != false`
	MACDuplicationDetection MACDuplicationDetection `json:"macDuplicationDetection,omitempty"`

	// Enable MAC learning for this BridgeDomain.
	// +eda:ui:title="MAC Learning"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=900
	// +kubebuilder:default={"enabled": true, "agingTimeSeconds":300}
	MACLearning *MACLearning `json:"macLearning,omitempty"`
}

type MACLearning struct {
	// Enables or disables MAC learning for the BridgeDomain.
	// +kubebuilder:default=true
	// +kubebuilder:validation:Required
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1000
	// +eda:ui:title="Enabled"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled"`
	// Configurable aging time for dynamically learned mac addresses.
	// +eda:ui:title="MAC Aging"
	// +eda:ui:singlelinegroup="MACLimitAging"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=86400
	// +kubebuilder:validation:Minimum=60
	// +kubebuilder:default=300
	AgingTimeSeconds int32 `json:"agingTimeSeconds,omitempty"`
}

type BridgeDomainEncapOptions struct {
	// VXLAN encapsulation options. Only applicable if VXLAN encapsulation is used (Type=EVPNVXLAN).
	// +eda:ui:title="VXLAN Options"
	// +eda:ui:orderpriority=2000
	// +kubebuilder:validation:Optional
	VXLAN *BridgeDomainVXLANOptions `json:"vxlan,omitempty"`
	// MPLS encapsulation options. Only applicable if MPLS encapsulation is used (Type=EVPNMPLS).
	// +eda:ui:title="MPLS Options"
	// +eda:ui:orderpriority=5000
	// +kubebuilder:validation:Optional
	MPLS *BridgeDomainMPLSOptions `json:"mpls,omitempty"`
}

type BridgeDomainVXLANOptions struct {
	// VNI to use for this BridgeDomain, can be optionally left blank to have it allocated using the VNI Pool.
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=16777215
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="VNI"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=100
	// +eda:ui:title="VNI"
	VNI int32 `json:"vni,omitempty"`
	// Reference to a VNI pool to use for allocations if VNI is left blank.
	// +kubebuilder:default="vni-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:singlelinegroup="VNI"
	// +eda:ui:orderpriority=100
	// +eda:ui:title="VNI Allocation Pool"
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	VNIPool string `json:"vniPool,omitempty"`
	// Reference to a tunnel index pool to use for allocations.
	// +kubebuilder:default="tunnel-index-pool"
	// +eda:ui:columnspan=2
	// +eda:ui:category="EVIVNI"
	// +eda:ui:orderpriority=400
	// +eda:ui:title="Tunnel Index Allocation Pool"
	// +eda:ui:autocomplete=`{"group":"core.eda.nokia.com", "resource":"indexallocationpools"}`
	TunnelIndexPool string `json:"tunnelIndexPool,omitempty"`
}

type BridgeDomainMPLSOptions struct {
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

type MACDuplicationDetection struct {
	// Enables or disables Mac Duplication Detection.
	// +kubebuilder:default=false
	// +eda:ui:category="MDD"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=600
	// +eda:ui:title="Enabled"
	// +kubebuilder:validation:Optional
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled,omitempty"`
	// Monitoring window in minutes for detecting duplication on a given mac address.
	// +kubebuilder:validation:Maximum=15
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:default=3
	// +eda:ui:columnspan=2
	// +eda:ui:category="MDD"
	// +eda:ui:orderpriority=700
	// +eda:ui:title="Monitoring Window"
	// +eda:ui:singlelinegroup="HoldDownTimeMonitoringWindow"
	// +eda:ui:visibleif=`self.enabled === true`
	MonitoringWindowMinutes int32 `json:"monitoringWindowMinutes,omitempty"`
	// Time to wait in minutes from the moment a mac is declared duplicate to the mac is flushed from the bridge table.
	// +kubebuilder:validation:Maximum=60
	// +kubebuilder:validation:Minimum=2
	// +kubebuilder:default=9
	// +eda:ui:columnspan=2
	// +eda:ui:category="MDD"
	// +eda:ui:orderpriority=700
	// +eda:ui:title="Hold Down Time"
	// +eda:ui:singlelinegroup="HoldDownTimeMonitoringWindow"
	// +eda:ui:visibleif=`self.enabled === true`
	HoldDownTimeMinutes int32 `json:"holdDownTimeMinutes,omitempty"`
	// Number of moves a mac is allowed within the monitoring-window, before it is declared duplicate.
	// +kubebuilder:validation:Minimum=3
	// +kubebuilder:default=5
	// +eda:ui:columnspan=2
	// +eda:ui:category="MDD"
	// +eda:ui:orderpriority=800
	// +eda:ui:title="Number of Moves"
	// +eda:ui:singlelinegroup="ActionNumMoves"
	// +eda:ui:visibleif=`self.enabled === true`
	NumMoves int64 `json:"numMoves,omitempty"`
	// Action to take on the subinterface upon detecting at least one mac addresses as duplicate on the subinterface.
	// +kubebuilder:validation:Enum=Blackhole;OperDown;StopLearning
	// +kubebuilder:default="StopLearning"
	// +eda:ui:columnspan=2
	// +eda:ui:category="MDD"
	// +eda:ui:orderpriority=800
	// +eda:ui:title="Action"
	// +eda:ui:singlelinegroup="ActionNumMoves"
	// +eda:ui:visibleif=`self.enabled === true`
	Action MACDuplicationDetectionActionEnumType `json:"action,omitempty"`
}

type L2ProxyARPND struct {
	// +kubebuilder:validation:Optional
	// +kubebuilder:default=false
	// +eda:ui:singlelinegroup="ProxyARPND"
	// +eda:ui:columnspan=2
	// +eda:ui:category="L2ProxyARPND"
	// +eda:ui:orderpriority=900
	// +eda:ui:title="Proxy ARP"
	// Enables proxy ARP.
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ProxyARP *bool `json:"proxyARP,omitempty"`
	// +kubebuilder:default=false
	// +eda:ui:singlelinegroup="ProxyARPND"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=900
	// +eda:ui:category="L2ProxyARPND"
	// +eda:ui:title="Proxy ND"
	// Enables proxy ND.
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ProxyND *bool `json:"proxyND,omitempty"`
	// Configures dynamic learning of ARP/ND entries in the proxy table.
	// +eda:ui:category="L2ProxyARPND"
	// +eda:ui:orderpriority=1000
	// +eda:ui:title="Dynamic Learning"
	// +eda:ui:visibleif=`spec.l2proxyARPND.proxyARP === true || spec.l2proxyARPND.proxyND === true`
	DynamicLearning DynamicLearning `json:"dynamicLearning,omitempty"`
	// Configures IP duplication detection and resolution mechanisms.
	// +eda:ui:visibleif=`spec.l2proxyARPND.proxyARP === true || spec.l2proxyARPND.proxyND === true`
	// +eda:ui:category="L2ProxyARPND"
	// +eda:ui:orderpriority=1100
	// +eda:ui:title="L2 Proxy ARP/ND IP Duplication Detection"
	IPDuplication IPDuplication `json:"ipDuplication,omitempty"`
	// Maximum number of entries allowed in the proxy table of the bridge domain.
	// +kubebuilder:default=250
	// +kubebuilder:validation:Maximum=8192
	// +kubebuilder:validation:Minimum=1
	// +eda:ui:title="L2 Proxy ARP/ND Table Size"
	// +eda:ui:columnspan=2
	// +eda:ui:category="L2ProxyARPND"
	// +eda:ui:orderpriority=1200
	// +eda:ui:visibleif=`spec.l2proxyARPND.proxyARP === true || spec.l2proxyARPND.proxyND === true`
	MaxEntries int32 `json:"maxEntries,omitempty"`
}

type DynamicLearning struct {
	// Enables or disables Dynamic Learning.
	// +kubebuilder:default=false
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=1300
	// +eda:ui:title="Enabled"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled,omitempty"`

	// Aging timer value for the proxy entries in seconds. If not set, this indicates that the entries are never flushed.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=86400
	// +kubebuilder:validation:Minimum=60
	// +eda:ui:orderpriority=1400
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="AgeTimeSendRefresh"
	// +eda:ui:title="Age Time"
	AgingTimeSeconds int32 `json:"agingTimeSeconds,omitempty"`

	// The interval determines the frequency at which the system generates three ARP Requests or Neighbor Solicitations with the intent to refresh the proxy entry. The refresh is sent within the age-time window.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=86400
	// +kubebuilder:validation:Minimum=120
	// +eda:ui:orderpriority=1400
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="AgeTimeSendRefresh"
	// +eda:ui:title="Send Refresh Interval"
	RefreshIntervalSeconds int32 `json:"refreshIntervalSeconds,omitempty"`
}

type IPDuplication struct {
	// Enables or disables IP Duplication.
	// +kubebuilder:validation:Optional
	// +kubebuilder:default=false
	// +eda:ui:category="IPDD"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=1500
	// +eda:ui:title="Enabled"
	// +kubebuilder:validation:Optional
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled,omitempty"`

	// Monitoring window for detecting duplication on a given IP address in the proxy ARP/ND table.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=15
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:default=3
	// +eda:ui:category="IPDD"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1600
	// +eda:ui:singlelinegroup="MonWinNumMoves"
	// +eda:ui:visibleif=`spec.l2proxyARPND.ipDuplication.enabled === true`
	// +eda:ui:title="Monitoring Window"
	MonitoringWindowMinutes int32 `json:"monitoringWindowMinutes,omitempty"`

	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=10
	// +kubebuilder:validation:Minimum=3
	// +eda:ui:category="IPDD"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1600
	// +eda:ui:title="Number of Moves"
	// +eda:ui:singlelinegroup="MonWinNumMoves"
	// +eda:ui:visibleif=`spec.l2proxyARPND.ipDuplication.enabled === true`
	// +kubebuilder:default=5
	// Number of moves in the proxy ARP/ND table that an IP is allowed within the monitoring-window.
	NumMoves int32 `json:"numMoves,omitempty"`

	// Time to wait in minutes from the moment an IP is declared duplicate to the time the IP is removed from the proxy ARP/ND table.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=60
	// +kubebuilder:validation:Minimum=2
	// +eda:ui:category="IPDD"
	// +eda:ui:columnspan=2
	// +eda:ui:orderpriority=1700
	// +eda:ui:visibleif=`spec.l2proxyARPND.ipDuplication.enabled === true`
	// +kubebuilder:default=9
	// +eda:ui:title="Hold Down Time"
	HoldDownTimeMinutes int32 `json:"holdDownTimeMinutes,omitempty"`
}

// BridgeDomainStatus defines the observed state of BridgeDomain
// +kubebuilder:storageversion
type BridgeDomainStatus struct {
	// Indicates the health score of the VNET.
	// +eda:ui:title="Health Score"
	// +eda:ui:orderpriority=200
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Health"
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`

	// Indicates the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:orderpriority=200
	HealthScoreReason string `json:"healthScoreReason,omitempty"`

	// Operational state of the VNET.
	// +eda:ui:title="Operational State"
	// +eda:ui:orderpriority=100
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Health"
	// +eda:ui:render=`{"condition":"field===\"Up\"", "color":"kpi_success", "icon": "ArrowUpCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Degraded\"", "color":"kpi_major", "icon": "AlarmCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Down\"", "color":"kpi_critical", "icon": "ArrowDownCircle"}`
	// +eda:ui:render=`{"condition":"field===\"Unknown\"", "color":"kpi_warning", "icon": "RemoveCircle"}`
	// +kubebuilder:validation:Enum=Up;Down;Degraded;Unknown
	OperationalState string `json:"operationalState,omitempty"`

	// The time when the state of the resource last changed.
	// +eda:ui:title="Last Change"
	// +eda:ui:format="date-time"
	// +eda:ui:orderpriority=300
	LastChangeTime string `json:"lastChangeTime,omitempty"`

	// VNI in use for this bridge domain.
	// +eda:ui:title="VNI"
	// +eda:ui:orderpriority=400
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="identifier"
	VNI int64 `json:"vni,omitempty"`

	// EVI in use for this bridge domain.
	// +eda:ui:title="EVI"
	// +eda:ui:orderpriority=500
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="identifier"
	EVI int64 `json:"evi,omitempty"`

	// Vxlan tunnel index in use.
	// +eda:ui:title="Tunnel Index"
	// +eda:ui:orderpriority=800
	// +eda:ui:columnspan=2
	TunnelIndex int64 `json:"tunnelIndex,omitempty"`

	// Import route target for this bridge domain.
	// +eda:ui:title="Import Target"
	// +eda:ui:orderpriority=700
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="targets"
	ImportTarget string `json:"importTarget,omitempty"`

	// Export route target for this bridge domain.
	// +eda:ui:title="Export Target"
	// +eda:ui:orderpriority=700
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="targets"
	ExportTarget string `json:"exportTarget,omitempty"`

	// Number of sub-interfaces attached to the BridgeDomain.
	// +eda:ui:title="Number of Sub-Interfaces"
	// +eda:ui:orderpriority=900
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Subinterfaces"
	NumSubinterfaces int64 `json:"numSubinterfaces,omitempty"`

	// Number of oper-down sub-interfaces attached to the BridgeDomain.
	// +eda:ui:title="Number of Operational Down Sub-Interfaces"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Subinterfaces"
	NumSubinterfacesOperDown int64 `json:"numSubinterfacesOperDown,omitempty"`

	// Number of nodes which have the BridgeDomain configured (min 1 sub-interface).
	// +eda:ui:title="Number of Nodes"
	// +eda:ui:orderpriority=1100
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Nodes"
	NumNodes int64 `json:"numNodes,omitempty"`

	// Nodes which have the BridgeDomain configured (min 1 sub-interface).
	// +eda:ui:title="Nodes"
	// +eda:ui:orderpriority=1200
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Nodes"
	Nodes []string `json:"nodes,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=bridgedomains,scope=Namespaced
// +kubebuilder:printcolumn:name="VNI",type=string,JSONPath=`.status.vni`
// +kubebuilder:printcolumn:name="EVI",type=string,JSONPath=`.status.evi`
// +kubebuilder:printcolumn:name="Import Target",type=string,JSONPath=`.status.importTarget`
// +kubebuilder:printcolumn:name="Export Target",type=string,JSONPath=`.status.exportTarget`
// +kubebuilder:printcolumn:name="OperDown SubIf",type=string,JSONPath=`.status.numSubinterfacesOperDown`
// +kubebuilder:printcolumn:name="Total SubIf",type=string,JSONPath=`.status.numSubinterfaces`
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChangeTime",type=string,JSONPath=`.status.lastChangeTime`
// +kubebuilder:storageversion
type BridgeDomain struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   BridgeDomainSpec   `json:"spec,omitempty"`
	Status BridgeDomainStatus `json:"status,omitempty"`
}

// +kubebuilder:object:root=true
// BridgeDomainList contains a list of BridgeDomain
// +kubebuilder:storageversion
type BridgeDomainList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []BridgeDomain `json:"items"`
}

func init() {
	SchemeBuilder.Register(&BridgeDomain{}, &BridgeDomainList{})
}

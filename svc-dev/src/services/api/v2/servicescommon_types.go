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

type Ingress struct {
	// List of Filter references to use at ingress.
	// +eda:ui:title="Filters"
	// +eda:ui:orderpriority=100
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="FiltersClassifiers"
	// +eda:ui:autocomplete=`{"group":"filters.eda.nokia.com", "resource":"filters"}`
	// +listType=set
	Filters []string `json:"filters,omitempty"`
	// List of QoS Ingress policy references to use at ingress.
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="QoS Policy"
	// +eda:ui:title="QoS Ingress Policy"
	// +eda:ui:orderpriority=400
	// +eda:ui:autocomplete=`{"group":"qos.eda.nokia.com", "resource":"ingresspolicys"}`
	// +listType=set
	QosPolicies []string `json:"qosPolicies,omitempty"`
}

type Egress struct {
	// List of Filter references to use at egress.
	// +eda:ui:autocomplete=`{"group":"filters.eda.nokia.com", "resource":"filters"}`
	// +eda:ui:orderpriority=300
	// +eda:ui:title="Filters"
	// +listType=set
	Filters []string `json:"filters,omitempty"`
	// List of QoS Egress policy references to use at egress.
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="QoS Policy"
	// +eda:ui:title="QoS Egress Policy"
	// +eda:ui:orderpriority=400
	// +eda:ui:autocomplete=`{"group":"qos.eda.nokia.com", "resource":"egresspolicys"}`
	// +listType=set
	QosPolicies []string `json:"qosPolicies,omitempty"`
}

type RouterAdvertisement struct {
	// Enable or disable IPv6 router advertisements.
	// +kubebuilder:default=false
	// +eda:ui:title="Enable Router Advertisements"
	// +eda:ui:columnspan=2
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled"`
	// The current hop limit to advertise in the router advertisement messages.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=255
	// +kubebuilder:default=64
	// +eda:ui:title="Current Hop Limit"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="HopLimitMTU"
	CurrentHopLimit int32 `json:"currentHopLimit"`
	// The IP MTU to advertise in the router advertisement messages.
	// +kubebuilder:validation:Minimum=1280
	// +kubebuilder:validation:Maximum=9486
	// +eda:ui:title="IP MTU"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="HopLimitMTU"
	IPMTU int32 `json:"ipMTU,omitempty"`
	// Enable DHCPv6 for address configuration (M-bit).
	// +kubebuilder:default=false
	// +eda:ui:title="Managed Configuration Flag"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="DHCPConfig"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	ManagedConfigurationFlag *bool `json:"managedConfigurationFlag"`
	// Enable DHCPv6 for other configuration (O-bit).
	// +kubebuilder:default=false
	// +eda:ui:title="Other Configuration Flag"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="DHCPConfig"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	OtherConfigurationFlag *bool `json:"otherConfigurationFlag"`
	// Maximum time between router advertisements (in seconds).
	// +kubebuilder:validation:Minimum=4
	// +kubebuilder:validation:Maximum=1800
	// +kubebuilder:default=600
	// +eda:ui:title="Maximum Advertisement Interval"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="AdvertisementIntervals"
	MaxAdvertisementIntervalSeconds int32 `json:"maxAdvertisementIntervalSeconds"`
	// Minimum time between router advertisements (in seconds).
	// +kubebuilder:validation:Minimum=3
	// +kubebuilder:validation:Maximum=1350
	// +kubebuilder:default=200
	// +eda:ui:title="Minimum Advertisement Interval"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="AdvertisementIntervals"
	MinAdvertisementIntervalSeconds int32 `json:"minAdvertisementIntervalSeconds"`
	// Time in milliseconds for Neighbor Unreachability Detection.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=3600000
	// +kubebuilder:default=0
	// +eda:ui:title="Reachable Time"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="TimingConfig"
	ReachableTimeMs int32 `json:"reachableTimeMs,omitempty"`
	// Time in milliseconds between retransmitted NS messages.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=1800000
	// +kubebuilder:default=0
	// +eda:ui:title="Retransmit Time"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="TimingConfig"
	RetransmitTimeMs int32 `json:"retransmitTimeMs"`
	// Router lifetime in seconds for default gateway.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:validation:Maximum=9000
	// +kubebuilder:default=1800
	// +eda:ui:title="Router Lifetime"
	// +eda:ui:columnspan=2
	RouterLifetimeSeconds int32 `json:"routerLifetimeSeconds"`
	// IPv6 prefixes to advertise in router advertisements.
	// +eda:ui:title="Prefixes"
	// +eda:ui:columnspan=4
	// +listType=map
	// +listMapKey=prefix
	Prefixes []IPv6Prefix `json:"prefixes,omitempty"`
}

// IPv6Prefix defines the configuration for an IPv6 prefix advertisement.
type IPv6Prefix struct {
	// An IPv6 global unicast address prefix.
	// +kubebuilder:validation:Required
	// +eda:ui:title="IPv6 Prefix"
	// +eda:ui:columnspan=4
	Prefix string `json:"prefix"`
	// When this is set in the prefix information option hosts can use the prefix for stateless address autoconfiguration (SLAAC).
	// +kubebuilder:default=true
	// +eda:ui:title="Autonomous Flag"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Flags"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	AutonomousFlag *bool `json:"autonomousFlag,omitempty"`
	// When this is set in the prefix information option hosts can use the prefix for on-link determination.
	// +kubebuilder:default=true
	// +eda:ui:title="On-Link Flag"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Flags"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	OnLinkFlag *bool `json:"onLinkFlag,omitempty"`
	// The length of time in seconds (relative to the time the packet is sent) that addresses generated from the prefix via stateless address autoconfiguration remain preferred.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:default=604800
	// +eda:ui:title="Preferred Lifetime"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Lifetimes"
	PreferredLifetimeSeconds int64 `json:"preferredLifetimeSeconds,omitempty"`
	// The length of time in seconds (relative to the time the packet is sent) that the prefix is valid for the purpose of on-link determination.
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:default=2592000
	// +eda:ui:title="Valid Lifetime"
	// +eda:ui:columnspan=2
	// +eda:ui:singlelinegroup="Lifetimes"
	ValidLifetimeSeconds int64 `json:"validLifetimeSeconds,omitempty"`
}

type IPv4Parameters struct {
	// Duration of time that dynamic ARP entries remain in the ARP cache before they expire.
	// +eda:ui:title="ARP Timeout"
	// +eda:ui:orderpriority=1000
	// +kubebuilder:validation:Optional
	// +kubebuilder:default=14400
	// +kubebuilder:validation:Minimum=0
	ARPTimeoutSeconds int64 `json:"arpTimeoutSeconds,omitempty"`
	// Enable or disable learning of unsolicited ARPs.
	// +kubebuilder:validation:Enum=Enabled;Disabled
	// +kubebuilder:default="Disabled"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	// +eda:ui:title="Learn Unsolicited ARPs"
	LearnUnsolicitedARP string `json:"learnUnsolicitedARP,omitempty"`
	// Allow receiving and forwarding of directed broadcast packets. Enabled when set to true.
	// +eda:ui:title="Directed Broadcast"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=1
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	DirectedBroadcast *bool `json:"directedBroadcast,omitempty"`
}

type IPv6Parameters struct {
	// Manages IPv6 Router Advertisement parameters.
	// +eda:ui:columnspan=4
	// +eda:ui:orderpriority=650
	// +eda:ui:title="Router Advertisement"
	RouterAdvertisement *RouterAdvertisement `json:"routerAdvertisement,omitempty"`
	// Enable or disable learning of unsolicited Neighbor Advertisements.
	// +kubebuilder:validation:Enum=All;Global;LinkLocal;Disabled
	// +kubebuilder:default="Disabled"
	// +eda:ui:orderpriority=400
	// +eda:ui:columnspan=2
	// +eda:ui:title="Unsolicited NA Learning"
	LearnUnsolicitedNA string `json:"learnUnsolicitedNA,omitempty"`
}

type HostRoutes struct {
	// Create host routes out of dynamic ARP/ND entries.
	// +eda:ui:title="Dynamic"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	Dynamic *HostRouteTypePopulate `json:"dynamic,omitempty"`
	// Create host routes out of EVPN learned ARP/ND entries.
	// +eda:ui:title="EVPN Learned"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	Evpn *HostRouteTypePopulate `json:"evpn,omitempty"`
	// Create host routes out of static ARP/ND entries.
	// +eda:ui:title="Static"
	// +eda:ui:orderpriority=3000
	// +eda:ui:columnspan=2
	Static *HostRouteTypePopulate `json:"static,omitempty"`
}

type HostRouteTypePopulate struct {
	// Enable population of host routes based on ARP/ND entries.
	// +eda:ui:title="Populate"
	// +eda:ui:orderpriority=1000
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	// +kubebuilder:default=false
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Populate *bool `json:"populate,omitempty"`
	// Enable datapath programming for host routes.
	// +eda:ui:title="Datapath Programming"
	// +eda:ui:orderpriority=2000
	// +eda:ui:columnspan=2
	// +eda:ui:visibleif=`self.populate === true`
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	DatapathProgramming *bool `json:"datapathProgramming,omitempty"`
}

// +kubebuilder:validation:MinLength=1
// +kubebuilder:validation:MaxLength=253
// +kubebuilder:validation:Pattern:="^[a-z0-9]([-a-z0-9]*[a-z0-9])?(\\.[a-z0-9]([-a-z0-9]*[a-z0-9])?)*$"
type DNS1123Subdomain string

// +kubebuilder:validation:Enum=LDP;RSVP;BGP;SR-ISIS;SR-OSPFv2;SR-OSPFv3
type TunnelType string

type BFD struct {
	// +kubebuilder:validation:Requires
	// +kubebuilder:default=false
	// +eda:ui:category="BFD"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=300
	// +kubebuilder:default=false
	// Enables Biforward Detection.
	// +eda:ui:title="Enabled"
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	Enabled *bool `json:"enabled"`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=100000
	// +kubebuilder:validation:Minimum=10
	// +kubebuilder:default=1000
	// +eda:ui:title="Transmit Interval"
	// +eda:ui:singlelinegroup="TransmitReceiveInterval"
	// +eda:ui:category="BFD"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=400
	// +eda:ui:visibleif=`self.enabled === true`
	// The minimum interval in milliseconds between transmission of BFD control packets.
	DesiredMinTransmitIntMs int32 `json:"desiredMinTransmitIntMs,omitempty"`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=100000
	// +kubebuilder:validation:Minimum=10
	// +kubebuilder:default=1000
	// +eda:ui:title="Receive Interval"
	// +eda:ui:singlelinegroup="TransmitReceiveInterval"
	// +eda:ui:category="BFD"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=400
	// +eda:ui:visibleif=`self.enabled === true`
	// The minimum interval in milliseconds between received BFD control packets that this system should support.
	RequiredMinReceiveIntMs int32 `json:"requiredMinReceiveIntMs,omitempty"`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=20
	// +kubebuilder:validation:Minimum=3
	// +kubebuilder:default=3
	// +eda:ui:title="Multiplier"
	// +eda:ui:singlelinegroup="MultiplierMinEcho"
	// +eda:ui:category="BFD"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=400
	// +eda:ui:visibleif=`self.enabled === true`
	// The number of packets that must be missed to declare this session as down.
	DetectionMultiplier int32 `json:"detectionMultiplier,omitempty"`
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=100000
	// +kubebuilder:validation:Minimum=0
	// +kubebuilder:default=0
	// +eda:ui:title="Minimum Echo Receive Interval"
	// +eda:ui:singlelinegroup="MultiplierMinEcho"
	// +eda:ui:category="BFD"
	// +eda:ui:columnspan=1
	// +eda:ui:orderpriority=400
	// +eda:ui:visibleif=`self.enabled === true`
	// The minimum interval between echo packets the local node can receive.
	RequiredMinEchoReceiveIntMs int32 `json:"requiredMinEchoReceiveIntMs,omitempty"`
	// Sets custom IP TTL or Hop Limit for multi-hop BFD sessions packets. Not applicable to single-hop BFD sessions.
	// +kubebuilder:validation:Optional
	// +kubebuilder:validation:Maximum=255
	// +kubebuilder:validation:Minimum=2
	// +eda:ui:title="IP TTL/Hop Limit"
	// +eda:ui:orderpriority=9000
	// +eda:ui:columnspan=1
	// +eda:ui:visibleif=`self.enabled === true`
	TTL int32 `json:"ttl,omitempty"`
}

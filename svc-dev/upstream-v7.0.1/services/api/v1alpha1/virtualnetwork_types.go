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

package v1alpha1

import (
	protocols "eda.nokia.com/protocols/api/v1alpha1"
	routingpoliciesv1alpha1 "eda.nokia.com/routingpolicies/api/v1alpha1"
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

type VirtualNetworkBridgeDomain struct {
	// +kubebuilder:validation:Required
	// The name of the BridgeDomain.
	// +eda:ui:title="Bridge Domain Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the BridgeDomain
	// +eda:ui:title="Bridge Domain Spec"
	BridgeDomainSpec `json:"spec"`
}

type VirtualNetworkRouter struct {
	// +kubebuilder:validation:Required
	// The name of the Router.
	// +eda:ui:title="Router Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the Router
	// +eda:ui:title="Router Spec"
	RouterSpec `json:"spec"`
}

type VirtualNetworkVLAN struct {
	// +kubebuilder:validation:Required
	// The name of the VLAN.
	// +eda:ui:title="VLAN Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the Vlan
	// +eda:ui:title="VLAN Spec"
	VLANSpec `json:"spec"`
}

type VirtualNetworkRoutedInterface struct {
	// +kubebuilder:validation:Required
	// The name of the RoutedInterface.
	// +eda:ui:title="Routed Interface Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the RoutedInterface
	// +eda:ui:title="Routed Interface Spec"
	RoutedInterfaceSpec `json:"spec"`
}

type VirtualNetworkBridgeInterface struct {
	// +kubebuilder:validation:Required
	// The name of the BridgeInterface.
	// +eda:ui:title="Bridge Interface Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the BridgeInterface
	// +eda:ui:title="Bridge Interface Spec"
	BridgeInterfaceSpec `json:"spec"`
}

type VirtualNetworkIRBInterface struct {
	// The name of the IrbInterface.
	// +eda:ui:title="IRB Interface Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the IrbInterface
	// +eda:ui:title="IRB Interface Spec"
	IRBInterfaceSpec `json:"spec"`
}

type VirtualNetworkBGPGroup struct {
	// The name of the BgpGroup.
	// +eda:ui:title="BGP Group Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the BgpGroup
	// +eda:ui:title="BGP Group Spec"
	BGPGroup protocols.BGPGroupSpec `json:"spec"`
}

type VirtualNetworkBGPPeer struct {
	// The name of the BgpPeer.
	// +eda:ui:title="BGP Peer Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// Specification of the BgpPeer
	// +eda:ui:title="BGP Peer Spec"
	BGPPeer protocols.BGPPeerSpec `json:"spec"`
}

type VirtualNetworkProtocols struct {
	// BGP Protocol.
	// +eda:ui:title="BGP"
	BGP VirtualNetworkBGP `json:"bgp,omitempty"`
	// Routing Policies.
	// +eda:ui:title="Routing Policies"
	RoutingPolicies VirtualNetworkRoutingPolicies `json:"routingPolicies,omitempty"`
	// List of Static Routes within this VirtualNetwork. [emits=StaticRoute]
	// +eda:ui:title="Static Routes"
	StaticRoutes []VirtualNetworkStaticRoute `json:"staticRoutes,omitempty"`
}

type VirtualNetworkRoutingPolicies struct {
	// List of Policies.  [emits=Policy]
	// +eda:ui:title="Policies"
	Policies []VirtualNetworkPolicies `json:"policies,omitempty"`
	// List of PrefixSet [emits=PrefixSet]
	// +eda:ui:title="Prefix Sets"
	PrefixSets []VirtualNetworkPrefixSet `json:"prefixSets,omitempty"`
}

type VirtualNetworkPolicies struct {
	// Name of the Policy.
	// +eda:ui:title="Policy Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// A policy
	// +eda:ui:title="Policy Spec"
	Policy routingpoliciesv1alpha1.PolicySpec `json:"spec,omitempty"`
}

type VirtualNetworkPrefixSet struct {
	// Name of the PrefixSet.
	// +eda:ui:title="Prefix Set Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// A PrefixSets
	// +eda:ui:title="Prefix Set Spec"
	PrefixSet routingpoliciesv1alpha1.PrefixSetSpec `json:"spec,omitempty"`
}

type VirtualNetworkBGP struct {
	// List of BgpGroups. [emits=BGPGroup]
	// +eda:ui:title="BGP Groups"
	BGPGroups []VirtualNetworkBGPGroup `json:"bgpGroups,omitempty"`
	// List of BgpPeers [emits=BGPPeer]
	// +eda:ui:title="BGP Peers"
	BGPPeers []VirtualNetworkBGPPeer `json:"bgpPeers,omitempty"`
}

type VirtualNetworkStaticRoute struct {
	// Name of the StaticRoute.
	// +eda:ui:title="Static Route Name"
	// +eda:ui:uniquekey=true
	Name string `json:"name"`
	// A StaticRoutes
	// +eda:ui:title="Static Route Spec"
	StaticRoute protocols.StaticRouteSpec `json:"spec,omitempty"`
}

// VirtualNetworkSpec defines the desired state of VirtualNetwork
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetworkSpec struct {
	// List of Routers.[emits=Router]
	// +eda:ui:title="Routers"
	Routers []VirtualNetworkRouter `json:"routers,omitempty"`
	// List of Subnets. [emits=BridgeDomain]
	// +eda:ui:title="Bridge Domains"
	BridgeDomains []VirtualNetworkBridgeDomain `json:"bridgeDomains,omitempty"`
	// List of VLANs. [emits=VLAN]
	// +eda:ui:title="VLAN"
	VLANS []VirtualNetworkVLAN `json:"vlans,omitempty"`
	// List of RoutedInterface. [emits=RoutedInterface]
	// +eda:ui:title="Routed Interfaces"
	RoutedInterfaces []VirtualNetworkRoutedInterface `json:"routedInterfaces,omitempty"`
	// List of IRBInterfaces. [emits=IRBInterface]
	// +eda:ui:title="IRB Interfaces"
	IRBInterfaces []VirtualNetworkIRBInterface `json:"irbInterfaces,omitempty"`
	// Protocols to configure.
	// +eda:ui:title="Protocols"
	Protocols VirtualNetworkProtocols `json:"protocols,omitempty"`
	// List of BridgeInterfaces. [emits=BridgeInterface]
	// +eda:ui:title="Bridge Interfaces"
	BridgeInterfaces []VirtualNetworkBridgeInterface `json:"bridgeInterfaces,omitempty"`
}

type VirtualNetworkStatus struct {
	// Indicates the health score of the VNET.
	// +eda:ui:title="Health"
	// +eda:ui:visibleif=false
	// +kubebuilder:validation:Maximum=100
	Health int32 `json:"health,omitempty"`
	// Indicates the reason for the health score.
	// +eda:ui:title="Health Score Reason"
	// +eda:ui:visibleif=false
	HealthScoreReason string `json:"healthScoreReason,omitempty"`
	// Operational state of the VNET.
	// +eda:ui:title="Operational State"
	OperationalState string `json:"operationalState,omitempty"`
	// The time when the state of the resource last changed.
	// +eda:ui:title="Last Change"
	// +eda:ui:format="date-time"
	LastChange string `json:"lastChange,omitempty"`
	// List of Nodes on which the Router is deployed.
	// +eda:ui:title="Nodes"
	Nodes []string `json:"nodes,omitempty"`
	// Total number of Nodes on which the VNET is configured.
	// +eda:ui:title="Number of Nodes"
	NumNodes int64 `json:"numNodes,omitempty"`
	// Total number of sub-interfaces configured by the VNET.
	// +eda:ui:title="Number of Sub Interfaces"
	NumSubInterfaces int64 `json:"numSubInterfaces,omitempty"`
	// Total number of sub-interfaces configured by the VNET which are oper-down.
	// +eda:ui:title="Number of Sub Interfaces Oper Down"
	NumSubInterfacesOperDown int64 `json:"numSubInterfacesOperDown,omitempty"`
	// Total number of irb-interfaces configured by the VNET.
	// +eda:ui:title="Number of IRB Interfaces"
	NumIRBInterfaces int64 `json:"numIRBInterfaces,omitempty"`
	// Total number of irb-interfaces configured by the VNET which are oper-down.
	// +eda:ui:title="Number of IRB Interfaces Oper Down"
	NumIRBInterfacesOperDown int64 `json:"numIRBInterfacesOperDown,omitempty"`
	// Total number of routed-interfaces configured by the VNET.
	// +eda:ui:title="Number of Routed Interfaces"
	NumRoutedInterfaces int64 `json:"numRoutedInterfaces,omitempty"`
	// Total number of routed-interfaces configured by the VNET which are oper-down.
	// +eda:ui:title="Number of Routed Interfaces Oper Down"
	NumRoutedInterfacesOperDown int64 `json:"numRoutedInterfacesOperDown,omitempty"`
	// Total number of configured BGP Peers.
	// +eda:ui:title="Number of BGP Peers"
	NumBGPPeers int64 `json:"numBGPPeers,omitempty"`
	// Total Number of BGP Peer operationally down.
	// +eda:ui:title="Number of BGP Peers Oper Down"
	NumBGPPeersOperDown int64 `json:"numBGPPeersOperDown,omitempty"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=virtualnetworks,scope=Namespaced
// VirtualNetwork is the Schema for the virtualnetworks API
// +kubebuilder:printcolumn:name="OperationalState",type=string,JSONPath=`.status.operationalState`
// +kubebuilder:printcolumn:name="LastChange",type=string,JSONPath=`.status.lastChange`
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetwork struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   VirtualNetworkSpec   `json:"spec,omitempty"`
	Status VirtualNetworkStatus `json:"status,omitempty"`
}

// +kubebuilder:object:root=true
// VirtualNetworkList contains a list of VirtualNetwork
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type VirtualNetworkList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []VirtualNetwork `json:"items"`
}

func init() {
	SchemeBuilder.Register(&VirtualNetwork{}, &VirtualNetworkList{})
}

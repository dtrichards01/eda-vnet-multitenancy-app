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

package v1

import (
	metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

// RouterStateSpec defines the desired state of RouterState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type RouterStateSpec struct {
	// The name of the Router to configure on the device.
	// +kubebuilder:validation:Optional
	// +eda:ui:visibleif=false
	ConfiguredName string `json:"configuredName,omitempty"`
	// EVI in use for this Router
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=65535
	EVI int32 `json:"evi,omitempty"`
	// VNI in use for this Router
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=16777215
	VNI int32 `json:"vni,omitempty"`
	// Import route target for this Router, in the format 'target:N:N'
	// +kubebuilder:validation:Pattern=^target.*$
	ImportTarget string `json:"importTarget,omitempty"`
	// Export route target for this Router, in the format 'target:N:N'
	// +kubebuilder:validation:Pattern=^target.*$
	ExportTarget string `json:"exportTarget,omitempty"`
	// Vxlan tunnel index in use
	TunnelIndex int64 `json:"tunnelIndex,omitempty"`
}

// RouterStateStatus defines the observed state of RouterState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type RouterStateStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

/*
// +eda:alarm=RouterDown
name='RouterDown-{metadata.name}',
severity='Critical',
kind='RouterDown',
object_kind='Router',
object_name={metadata.name},
node={node},
description='This alarm is raised when a Router operational state is in the "down" state',
probable_cause='The Router will be "down" when all IRBInterfaces or RoutedInterfaces attached to it are operationally down',
remedial_action='Verify the operational state and health of the attached IRBInterfaces and RoutedInterfaces'
jspath=''
labels='localNode={node},Router={metadata.name}',
parent_alarm='IRBInterface-{name},RoutedInterfaceDown-{name}'

// +eda:alarm=RouterDegraded
name='RouterDegraded-{metadata.name}',
severity='Major',
kind='RouterDegraded',
object_kind='Router',
object_name={metadata.name},
node={node},
description='This alarm is raised when a Router operational state is in the "degraded" state',
probable_cause='The Router will be "degraded" when some IRBInterfaces or RoutedInterfaces attached to it are operationally down while some remain up',
remedial_action='Verify the operational state and health of the attached IRBInterfaces and RoutedInterfaces'
jspath=''
labels='localNode={node},Router={metadata.name}',
parent_alarm='IRBInterface-{name},RoutedInterfaceDown-{name}'

// +eda:alarm=NetworkInstanceDown
name='NetworkInstanceDown-{metadata.name}',
severity='Critical',
kind='NetworkInstanceDown',
object_kind='Router',
object_name={metadata.name},
node={node},
description='The alarm is raised when the operational state of the network-instance is "down."',
probable_cause='Misconfiguration of the network-instance',
remedial_action='Verify the configuration of the network-instance'
jspath=''
labels='localNode={node},Router={metadata.name}',
parent_alarm='none'

// +eda:alarm=VXLANInterfaceDown
name='VXLANInterfaceDown-{metadata.name}',
severity='Critical',
kind='VXLANInterfaceDown',
object_kind='Router',
object_name={metadata.name},
node={node},
description='The alarm is raised when the operational state of a VXLAN interface within {metadata.name} is "down.',
probable_cause='
	If oper-down-reason = vxlan-tunnel-down then "The VXLAN tunnel with a tunnel ID <id> on node  <node>"
	If oper-down-reason = net-inst-down then "The VXLAN tunnel with a tunnel ID <id> on node  <node>"
remedial_action='
	If oper-down-reason = vxlan-tunnel-down then "Check the state of the VXLAN tunnel associated with the VXLAN interface"
	If oper-down-reason = net-inst-down then "Check the state and health of of the network-instance"
'
jspath=''
labels='localNode={node},Router={metadata.name}'
parent_alarm='none'

// +eda:alarm=BGPEVPNInstanceDown
name='BGPEVPNInstanceDown-{metadata.name}',
severity='Critical',
kind='BGPEVPNInstanceDown',
object_kind='Router',
object_name={metadata.name},
node={node},
description='The alarm is raised when the operational state of a BGP EVPN instance within {metadata.name} is "down.',
probable_cause='
	If oper-down-reason = no-evi then "There is no EVI configured for this BGP instance."
	If oper-down-reason = network-instance-oper-down then "The network-instance associated with this Router is down."
	If oper-down-reason = no-vxlan-interface then "There is no VXLAN interface configured for this BGP instance."
	If oper-down-reason = bgp-vpn-instance-oper-down then "The associated BGP VPN instance is operationally down"'
remedial_action='
	If oper-down-reason = no-evi then "Ensure there is an EVI configured for the EVPN BGP instance"
	If oper-down-reason = network-instance-oper-down then "Verify the state of the network-instance"
	If oper-down-reason = no-vxlan-interface then "Ensure there is a VXLAN interface associated with the EVPN BGP instance"
	If oper-down-reason = bgp-vpn-instance-oper-down then "Verify the state of the associated VPN BGP instance"'
jspath=''
labels='localNode={node},Router={metadata.name}',
parent_alarm='
	If oper-down-reason = network-instance-oper-down then "NetworkInstanceDown-{metadata.name}"
	If oper-down-reason = no-vxlan-interface then "NetworkInstanceDown-{metadata.name}"
	Else = "None"
'
*/

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=routerstates,scope=Namespaced

// RouterState is the Schema for the routerstates API
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type RouterState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   RouterStateSpec   `json:"spec,omitempty"`
	Status RouterStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// RouterStateList contains a list of RouterState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type RouterStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []RouterState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&RouterState{}, &RouterStateList{})
}

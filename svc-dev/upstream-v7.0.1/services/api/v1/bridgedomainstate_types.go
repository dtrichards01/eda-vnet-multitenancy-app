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

// BridgeDomainStateSpec defines the desired state of BridgeDomainState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainStateSpec struct {
	// The name of the BridgeDomain to configure on the device.
	// +kubebuilder:validation:Optional
	// +eda:ui:visibleif=false
	ConfiguredName string `json:"configuredName,omitempty"`
	// EVI in use for this BridgeDomain
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=65535
	EVI int32 `json:"evi,omitempty"`
	// VNI in use for this BridgeDomain
	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=16777215
	VNI int32 `json:"vni,omitempty"`
	// Import route target for this BridgeDomain, in the format 'target:N:N'
	// +kubebuilder:validation:Pattern=^target.*$
	ImportTarget string `json:"importTarget,omitempty"`
	// Export route target for this BridgeDomain, in the format 'target:N:N'
	// +kubebuilder:validation:Pattern=^target.*$
	ExportTarget string `json:"exportTarget,omitempty"`
	// Vxlan tunnel index in use
	TunnelIndex int64 `json:"tunnelIndex,omitempty"`
}

// BridgeDomainStateStatus defines the observed state of BridgeDomainState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainStateStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

/*
// +eda:alarm=BridgeDomainDown
name='BridgeDomainDown-{metadata.name}',
severity='Critical',
kind='BridgeDomainDown',
object_kind='BridgeDomain',
object_name={metadata.name},
node={node},
description='This alarm is raised when a BridgeDomain operational state is in the "down" state.',
probable_cause='The BridgeDomain will be "down" when any VLANs or BridgeInterfaces attached to it are operationally "down"',
remedial_action='Verify the operational state and health of the attached VLANs and BridgeInterfaces'
jspath=''
labels='localNode={node},BridgeDomain={metadata.name}',
parent_alarm='VLANDown-{name},BridgeInterfaceDown-{name},VLANDegraded-{name},BridgeInterfaceDegraded-{name}'

// +eda:alarm=BridgeDomainDegraded
name='BridgeDomainDegraded-{metadata.name}',
severity='Major',
kind='BridgeDomainDegraded',
object_kind='BridgeDomain',
object_name={metadata.name},
node={node},
description='This alarm is raised when a BridgeDomain operational state is in the "degraded" state.',
probable_cause='The BridgeDomain will be "degraded" when any VLANs or BridgeInterfaces attached to it are operationally "down" or "degraded" while some remain "up"',
remedial_action='Verify the operational state and health of the attached VLANs and BridgeInterfaces'
jspath=''
labels='localNode={node},BridgeDomain={metadata.name}',
parent_alarm='VLANDown-{name},BridgeInterfaceDown-{name},VLANDegraded-{name},BridgeInterfaceDegraded-{name}'

// +eda:alarm=MacDuplicationDetected
name='MacDuplicationDetected-{metadata.name}',
severity='Major',
kind='MacDuplicationDetected',
object_kind='BridgeDomain',
object_name={metadata.name},
node={node},
description='This alarm is raised when a MAC address duplication has been detected. A MAC address is considered a duplicate when its number of detected moves is greater than a configured threshold within a configured time frame where the moves are observed. When the threshold is exceeded, the system holds on to the prior local destination of the MAC and executes an action.  MAC duplication detection properties are configured on the BridgeDomain {name}',
probable_cause='A layer 2 loop is present on this BridgeDomain',
remedial_action='Verify configuration of device with offending MAC address.  The destination of the duplicate MAC address is on Toponode {node} on interface {destination}'
jspath=''
labels='localNode={node},BridgeDomain={metadata.name}',
parent_alarm='none'

// +eda:alarm=NetworkInstanceDown
name='NetworkInstanceDown-{metadata.name}',
severity='Critical',
kind='NetworkInstanceDown',
object_kind='BridgeDomain',
object_name={metadata.name},
node={node},
description='The alarm is raised when the operational state of the network-instance is "down."',
probable_cause='Misconfiguration of the network-instance',
remedial_action='Verify the configuration of the network-instance'
jspath=''
labels='localNode={node},BridgeDomain={metadata.name}',
parent_alarm='none'

// +eda:alarm=VXLANInterfaceDown
name='VXLANInterfaceDown-{metadata.name}',
severity='Critical',
kind='VXLANInterfaceDown',
object_kind='BridgeDomain',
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
labels='localNode={node},BridgeDomain={metadata.name}',
parent_alarm='none'

// +eda:alarm=BGPEVPNInstanceDown
name='BGPEVPNInstanceDown-{metadata.name}',
severity='Critical',
kind='BGPEVPNInstanceDown',
object_kind='BridgeDomain',
object_name={metadata.name},
node={node},
description='The alarm is raised when the operational state of a BGP EVPN instance within {metadata.name} is "down".',
probable_cause='
	If oper-down-reason = no-evi then "There is no EVI configured for this BGP instance."
	If oper-down-reason = network-instance-oper-down then "The network-instance associated with this BridgeDomain is down."
	If oper-down-reason = no-vxlan-interface then "There is no VXLAN interface configured for this BGP instance."
	If oper-down-reason = bgp-vpn-instance-oper-down then "The associated BGP VPN instance is operationally down"'
remedial_action='
	If oper-down-reason = no-evi then "Ensure there is an EVI configured for the EVPN BGP instance"
	If oper-down-reason = network-instance-oper-down then "Verify the state of the network-instance"
	If oper-down-reason = no-vxlan-interface then "Ensure there is a VXLAN interface associated with the EVPN BGP instance"
	If oper-down-reason = bgp-vpn-instance-oper-down then "Verify the state of the associated VPN BGP instance"'
jspath=''
labels="localNode={node},BridgeDomain={metadata.name}",
parent_alarm='
	If oper-down-reason = network-instance-oper-down then "NetworkInstanceDown-{metadata.name}""
	If oper-down-reason = no-vxlan-interface then "NetworkInstanceDown-{metadata.name}"
	Else = "None"'
*/

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=bridgedomainstates,scope=Namespaced

// BridgeDomainState is the Schema for the bridgedomainstates API
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainState struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   BridgeDomainStateSpec   `json:"spec,omitempty"`
	Status BridgeDomainStateStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// BridgeDomainStateList contains a list of BridgeDomainState
// +kubebuilder:deprecatedversion:warning=This version is deprecated and will no longer be supported in the next version.
type BridgeDomainStateList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []BridgeDomainState `json:"items"`
}

func init() {
	SchemeBuilder.Register(&BridgeDomainState{}, &BridgeDomainStateList{})
}

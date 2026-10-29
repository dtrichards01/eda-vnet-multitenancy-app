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

var KDHCPRelayGVK = schema.GroupVersionKind{Group: GroupVersion.Group, Version: GroupVersion.Version, Kind: "DHCPRelay"}

// The DHCPRelay enables the forwarding of DHCP requests and responses between clients and servers across different networks. This resource allows for the configuration of various DHCP relay sub-options, such as CircuitID, RemoteID, and ClientLinkLayerAddress, to provide detailed client information. It also includes settings for specifying the router to reach the DHCP server, the list of DHCP servers to forward requests to, and selectors for Routed and IRB interfaces where the relay will be configured. Additionally, the GI Address option can be set to derive the Gateway IP address from the selected interface, ensuring correct routing of DHCP messages.
// +kubebuilder:storageversion
type DHCPRelaySpec struct {
	// List of servers to send the DHCP relayed packet to. These can be IP addresses or FQDN.
	// +eda:ui:title="Servers"
	// +eda:ui:columnspan=2
	// +kubebuilder:validation:Required
	// +kubebuilder:validation:MinItems=1
	// +eda:ui:orderpriority=100
	// +listType=set
	Servers []string `json:"servers"`

	// Router to be used to reach the DHCP server, if not specified the Router under which the source IRBInterface or RoutedInterface resides will be used.
	// +eda:ui:title="Router"
	// +eda:ui:columnspan=2
	// +eda:ui:autocomplete=`{"group":"services.eda.nokia.com", "resource":"routers"}`
	// +eda:ui:orderpriority=200
	Router string `json:"router,omitempty"`

	// Label selector to select the RoutedInterface on which to configure the DHCP relay.
	// +eda:ui:title="Routed Interface Selector"
	// +eda:ui:columnspan=2
	// +eda:ui:format="labelselector"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"services.eda.nokia.com","kind":"RoutedInterface"}`
	// +eda:ui:orderpriority=300
	// +eda:ui:singlelinegroup="selectors"
	// +listType=set
	RoutedInterfaceSelectors []string `json:"routedInterfaceSelectors,omitempty"`

	// Label selector to select the IRBInterface on which to configure the DHCP relay.
	// +eda:ui:title="IRB Interface Selector"
	// +eda:ui:columnspan=2
	// +eda:ui:format="labelselector"
	// +eda:ui:autocomplete=`{"type":"labelselector","group":"services.eda.nokia.com","kind":"IRBInterface"}`
	// +eda:ui:orderpriority=300
	// +eda:ui:singlelinegroup="selectors"
	// +listType=set
	IRBInterfaceSelectors []string `json:"irbInterfaceSelectors,omitempty"`

	// Set GI Address to the IP derived from the IRBInterface or RoutedInterface on which the DHCP relay is configured.
	// +eda:ui:title="Use GI Address"
	// +eda:ui:orderpriority=500
	// +eda:ui:render=`{"condition":"field===true", "color":"kpi_info", "icon": "ToggleOn", "text": "True"}`
	// +eda:ui:render=`{"condition":"field===false", "color":"kpi_disabled", "icon": "ToggleOff", "text": "False"}`
	GIAddress *bool `json:"giAddress,omitempty"`

	// DHCP Relay sub-options; available options are CircuitID, RemoteID, and ClientLinkLayerAddress.
	// +eda:ui:title="Sub Options"
	// +eda:ui:columnspan=2
	// +listType=set
	SubOptions []string `json:"subOptions,omitempty"`
}

// DHCPRelayStatus defines the observed state of DHCPRelay
// +kubebuilder:storageversion
type DHCPRelayStatus struct {
	// INSERT ADDITIONAL STATUS FIELDS - define observed state of cluster
	// Important: Run "make" to regenerate code after modifying this file
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status
// +kubebuilder:resource:path=dhcprelays,scope=Namespaced

// DHCPRelay is the Schema for the dhcprelays API
// +kubebuilder:storageversion
type DHCPRelay struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   DHCPRelaySpec   `json:"spec,omitempty"`
	Status DHCPRelayStatus `json:"status,omitempty"`
}

//+kubebuilder:object:root=true

// DHCPRelayList contains a list of DHCPRelay
// +kubebuilder:storageversion
type DHCPRelayList struct {
	metav1.TypeMeta `json:",inline"`
	metav1.ListMeta `json:"metadata,omitempty"`
	Items           []DHCPRelay `json:"items"`
}

func init() {
	SchemeBuilder.Register(&DHCPRelay{}, &DHCPRelayList{})
}

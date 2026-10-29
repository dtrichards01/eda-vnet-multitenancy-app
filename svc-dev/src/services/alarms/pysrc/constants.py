#!/usr/bin/env python3
# constants for alarms

SEVERITY_WARNING = 'warning'
SEVERITY_MINOR = 'minor'
SEVERITY_MAJOR = 'major'
SEVERITY_CRITICAL = 'critical'

SUBINTERFACE_DOWN_TYPE = 'SubinterfaceDown'
SUBINTERFACE_DOWN_GROUP = 'services.eda.nokia.com'
SUBINTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when the operational state of a subinterface is "down"'

ROUTED_INTERFACE_DOWN_TYPE = 'RoutedInterfaceDown'
ROUTED_INTERFACE_DOWN_KIND = 'RoutedInterface'
ROUTED_INTERFACE_DOWN_GROUP = 'services.eda.nokia.com'
ROUTED_INTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when a routed interface is in the "down" state.'

ROUTED_INTERFACE_DEGRADED_TYPE = 'RoutedInterfaceDegraded'
ROUTED_INTERFACE_DEGRADED_KIND = 'RoutedInterface'
ROUTED_INTERFACE_DEGRADED_GROUP = 'services.eda.nokia.com'
ROUTED_INTERFACE_DEGRADED_DESCRIPTION = 'This alarm is raised when a routed interface is in the "degraded" state.'

BRIDGE_INTERFACE_DOWN_TYPE = 'BridgeInterfaceDown'
BRIDGE_INTERFACE_DOWN_KIND = 'BridgeInterface'
BRIDGE_INTERFACE_DOWN_GROUP = 'services.eda.nokia.com'
BRIDGE_INTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when the BridgeInterface CR is in the "down" state.'

BRIDGE_INTERFACE_DEGRADED_TYPE = 'BridgeInterfaceDegraded'
BRIDGE_INTERFACE_DEGRADED_KIND = 'BridgeInterface'
BRIDGE_INTERFACE_DEGRADED_GROUP = 'services.eda.nokia.com'
BRIDGE_INTERFACE_DEGRADED_DESCRIPTION = 'This alarm is raised when the BridgeInterface CR is in the "degraded" state.'

VLAN_DOWN_TYPE = 'VLANDown'
VLAN_DOWN_KIND = 'VLAN'
VLAN_DOWN_GROUP = 'services.eda.nokia.com'
VLAN_DOWN_DESCRIPTION = 'This alarm is raised when all the subinterfaces associated with the VLAN are down.'

VLAN_DEGRADED_TYPE = 'VLANDegraded'
VLAN_DEGRADED_KIND = 'VLAN'
VLAN_DEGRADED_GROUP = 'services.eda.nokia.com'
VLAN_DEGRADED_DESCRIPTION = 'This alarm is raised when some but not all the sub-interfaces associated with the VLAN are down.'

IRB_INTERFACE_DOWN_TYPE = 'IRBInterfaceDown'
IRB_INTERFACE_DOWN_KIND = 'IRBInterface'
IRB_INTERFACE_DOWN_GROUP = 'services.eda.nokia.com'
IRB_INTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when an IRBInterface is in the "down" state.'

IRB_INTERFACE_DEGRADED_TYPE = 'IRBInterfaceDegraded'
IRB_INTERFACE_DEGRADED_KIND = 'IRBInterface'
IRB_INTERFACE_DEGRADED_GROUP = 'services.eda.nokia.com'
IRB_INTERFACE_DEGRADED_DESCRIPTION = 'This alarm is raised when an IRBInterface is in the "degraded" state.'

BRIDGE_DOMAIN_MEMBER_DOWN_TYPE = 'BridgeDomainMemberDown'
BRIDGE_DOMAIN_MEMBER_DOWN_KIND = 'BridgeDomain'
BRIDGE_DOMAIN_MEMBER_DOWN_GROUP = 'services.eda.nokia.com'
BRIDGE_DOMAIN_MEMBER_DOWN_DESCRIPTION = 'This alarm is raised when a BridgeDomain operational state is "down".'

BRIDGE_DOMAIN_DOWN_TYPE = 'BridgeDomainDown'
BRIDGE_DOMAIN_DOWN_KIND = 'BridgeDomain'
BRIDGE_DOMAIN_DOWN_GROUP = 'services.eda.nokia.com'
BRIDGE_DOMAIN_DOWN_DESCRIPTION = 'This alarm is raised when a BridgeDomain operational state is "down".'

BRIDGE_DOMAIN_DEGRADED_TYPE = 'BridgeDomainDegraded'
BRIDGE_DOMAIN_DEGRADED_KIND = 'BridgeDomain'
BRIDGE_DOMAIN_DEGRADED_GROUP = 'services.eda.nokia.com'
BRIDGE_DOMAIN_DEGRADED_DESCRIPTION = 'The alarm is raised when a BridgeDomain operational state is "degraded".'

VXLAN_INTERFACE_DOWN_TYPE = 'VXLANInterfaceDown'
VXLAN_INTERFACE_DOWN_GROUP = 'services.eda.nokia.com'
VXLAN_INTERFACE_DOWN_DESCRIPTION = 'The alarm is raised when the operational state of VXLAN interface is "down".'

ROUTER_MEMBER_DOWN_TYPE = 'RouterMemberDown'
ROUTER_MEMBER_DOWN_KIND = 'Router'
ROUTER_MEMBER_DOWN_GROUP = 'services.eda.nokia.com'
ROUTER_MEMBER_DOWN_DESCRIPTION = 'This alarm is raised when the operational state of a Router instance on a given node is "down".'

ROUTER_DOWN_TYPE = 'RouterDown'
ROUTER_DOWN_KIND = 'Router'
ROUTER_DOWN_GROUP = 'services.eda.nokia.com'
ROUTER_DOWN_DESCRIPTION = 'This alarm is raised when a Router operational state is "down".'

ROUTER_DEGRADED_TYPE = 'RouterDegraded'
ROUTER_DEGRADED_KIND = 'Router'
ROUTER_DEGRADED_GROUP = 'services.eda.nokia.com'
ROUTER_DEGRADED_DESCRIPTION = 'This alarm is raised when a Router operational state is "degraded".'

VIRTUAL_NETWORK_DOWN_TYPE = 'VirtualNetworkDown'
VIRTUAL_NETWORK_DOWN_KIND = 'VirtualNetwork'
VIRTUAL_NETWORK_DOWN_GROUP = 'services.eda.nokia.com'
VIRTUAL_NETWORK_DOWN_DESCRIPTION = 'This alarm is raised when the operational state of the VirtualNetwork is "Down"'

VIRTUAL_NETWORK_DEGRADED_TYPE = 'VirtualNetworkDegraded'
VIRTUAL_NETWORK_DEGRADED_KIND = 'VirtualNetwork'
VIRTUAL_NETWORK_DEGRADED_GROUP = 'services.eda.nokia.com'
VIRTUAL_NETWORK_DEGRADED_DESCRIPTION = 'This alarm is raised when the operational state of the VirtualNetwork is "Degraded"'

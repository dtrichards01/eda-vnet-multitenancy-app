#!/usr/bin/env python3
# constants for alarms

SEVERITY_WARNING = 'warning'
SEVERITY_MINOR = 'minor'
SEVERITY_MAJOR = 'major'
SEVERITY_CRITICAL = 'critical'

SUBINTERFACE_DOWN_TYPE = 'SubinterfaceDown'
SUBINTERFACE_DOWN_GROUP = 'routing.eda.nokia.com'
SUBINTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when the operational state of a subinterface is "down"'

DEFAULT_INTERFACE_DOWN_TYPE = 'DefaultInterfaceDown'
DEFAULT_INTERFACE_DOWN_KIND = 'DefaultInterface'
DEFAULT_INTERFACE_DOWN_GROUP = 'routing.eda.nokia.com'
DEFAULT_INTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when a Default Interface operational state is in the "down" state'

DEFAULT_LOOPBACK_INTERFACE_DOWN_TYPE = 'DefaultLoopbackInterfaceDown'
DEFAULT_LOOPBACK_INTERFACE_DOWN_KIND = 'DefaultLoopbackInterface'
DEFAULT_LOOPBACK_INTERFACE_DOWN_GROUP = 'routing.eda.nokia.com'
DEFAULT_LOOPBACK_INTERFACE_DOWN_DESCRIPTION = 'This alarm is raised when a Default Loppback Interface operational state is in the "down" state'

DEFAULT_ROUTER_DOWN_TYPE = 'DefaultRouterDown'
DEFAULT_ROUTER_DOWN_KIND = 'DefaultRouter'
DEFAULT_ROUTER_DOWN_GROUP = 'routing.eda.nokia.com'
DEFAULT_ROUTER_DOWN_DESCRIPTION = 'This alarm is raised when a DefaultRouter operational state is in the "down" state'

DEFAULT_ROUTER_DEGRADED_TYPE = 'DefaultRouterDegraded'
DEFAULT_ROUTER_DEGRADED_KIND = 'DefaultRouter'
DEFAULT_ROUTER_DEGRADED_GROUP = 'routing.eda.nokia.com'
DEFAULT_ROUTER_DEGRADED_DESCRIPTION = 'This alarm is raised when a DefaultRouter operational state is in the "degraded" state'

ACTIVE_DRAIN_TYPE = 'ActiveDrain'
ACTIVE_DRAIN_KIND = 'DefaultRouter'
ACTIVE_DRAIN_GROUP = 'routing.eda.nokia.com'
ACTIVE_DRAIN_DESCRIPTION = 'This alarm is raised if an active drain is present on the resource.'

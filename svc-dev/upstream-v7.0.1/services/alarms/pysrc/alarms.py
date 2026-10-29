#!/usr/bin/env python3
# Auto-generated functions based on your alarms in the alarms.yaml file
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_state as estate
from .constants import *


def raise_subinterface_down_alarm(
        name: str,
        resource: str,
        kind: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=SUBINTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=kind,
        group=SUBINTERFACE_DOWN_GROUP,
        description=SUBINTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_routed_interface_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=ROUTED_INTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=ROUTED_INTERFACE_DOWN_KIND,
        group=ROUTED_INTERFACE_DOWN_GROUP,
        description=ROUTED_INTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_routed_interface_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=ROUTED_INTERFACE_DEGRADED_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=ROUTED_INTERFACE_DEGRADED_KIND,
        group=ROUTED_INTERFACE_DEGRADED_GROUP,
        description=ROUTED_INTERFACE_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_bridge_interface_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=BRIDGE_INTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=BRIDGE_INTERFACE_DOWN_KIND,
        group=BRIDGE_INTERFACE_DOWN_GROUP,
        description=BRIDGE_INTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_bridge_interface_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=BRIDGE_INTERFACE_DEGRADED_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=BRIDGE_INTERFACE_DEGRADED_KIND,
        group=BRIDGE_INTERFACE_DEGRADED_GROUP,
        description=BRIDGE_INTERFACE_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_vlan_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=VLAN_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=VLAN_DOWN_KIND,
        group=VLAN_DOWN_GROUP,
        description=VLAN_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_vlan_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=VLAN_DEGRADED_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=VLAN_DEGRADED_KIND,
        group=VLAN_DEGRADED_GROUP,
        description=VLAN_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_irb_interface_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=IRB_INTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=IRB_INTERFACE_DOWN_KIND,
        group=IRB_INTERFACE_DOWN_GROUP,
        description=IRB_INTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_irb_interface_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=IRB_INTERFACE_DEGRADED_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=IRB_INTERFACE_DEGRADED_KIND,
        group=IRB_INTERFACE_DEGRADED_GROUP,
        description=IRB_INTERFACE_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_bridge_domain_member_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=BRIDGE_DOMAIN_MEMBER_DOWN_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=BRIDGE_DOMAIN_MEMBER_DOWN_KIND,
        group=BRIDGE_DOMAIN_MEMBER_DOWN_GROUP,
        description=BRIDGE_DOMAIN_MEMBER_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_bridge_domain_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=BRIDGE_DOMAIN_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=BRIDGE_DOMAIN_DOWN_KIND,
        group=BRIDGE_DOMAIN_DOWN_GROUP,
        description=BRIDGE_DOMAIN_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_bridge_domain_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=BRIDGE_DOMAIN_DEGRADED_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=BRIDGE_DOMAIN_DEGRADED_KIND,
        group=BRIDGE_DOMAIN_DEGRADED_GROUP,
        description=BRIDGE_DOMAIN_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_vxlan_interface_down_alarm(
        name: str,
        resource: str,
        kind: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=VXLAN_INTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=kind,
        group=VXLAN_INTERFACE_DOWN_GROUP,
        description=VXLAN_INTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_router_member_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=ROUTER_MEMBER_DOWN_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=ROUTER_MEMBER_DOWN_KIND,
        group=ROUTER_MEMBER_DOWN_GROUP,
        description=ROUTER_MEMBER_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_router_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=ROUTER_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=ROUTER_DOWN_KIND,
        group=ROUTER_DOWN_GROUP,
        description=ROUTER_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_router_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=ROUTER_DEGRADED_TYPE,
        severity=SEVERITY_MAJOR,
        resource=resource,
        kind=ROUTER_DEGRADED_KIND,
        group=ROUTER_DEGRADED_GROUP,
        description=ROUTER_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_virtual_network_down_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=VIRTUAL_NETWORK_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=VIRTUAL_NETWORK_DOWN_KIND,
        group=VIRTUAL_NETWORK_DOWN_GROUP,
        description=VIRTUAL_NETWORK_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_virtual_network_degraded_alarm(
        name: str,
        resource: str,
        ns: str | None = None,
        probable_cause: str | None = None,
        remedial_action: str | None = None,
        jspath: list[str] | None = None,
        parent_alarm: list[str] | None = None,
        targets_affected: list | None = None,
        additional_text: str | None = None
):
    estate.update_alarm(
        name=name,
        alarm_type=VIRTUAL_NETWORK_DEGRADED_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=VIRTUAL_NETWORK_DEGRADED_KIND,
        group=VIRTUAL_NETWORK_DEGRADED_GROUP,
        description=VIRTUAL_NETWORK_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )

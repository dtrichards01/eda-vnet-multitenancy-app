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


def raise_default_interface_down_alarm(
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
        alarm_type=DEFAULT_INTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=DEFAULT_INTERFACE_DOWN_KIND,
        group=DEFAULT_INTERFACE_DOWN_GROUP,
        description=DEFAULT_INTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_default_loopback_interface_down_alarm(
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
        alarm_type=DEFAULT_LOOPBACK_INTERFACE_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=DEFAULT_LOOPBACK_INTERFACE_DOWN_KIND,
        group=DEFAULT_LOOPBACK_INTERFACE_DOWN_GROUP,
        description=DEFAULT_LOOPBACK_INTERFACE_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_default_router_down_alarm(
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
        alarm_type=DEFAULT_ROUTER_DOWN_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=DEFAULT_ROUTER_DOWN_KIND,
        group=DEFAULT_ROUTER_DOWN_GROUP,
        description=DEFAULT_ROUTER_DOWN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_default_router_degraded_alarm(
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
        alarm_type=DEFAULT_ROUTER_DEGRADED_TYPE,
        severity=SEVERITY_CRITICAL,
        resource=resource,
        kind=DEFAULT_ROUTER_DEGRADED_KIND,
        group=DEFAULT_ROUTER_DEGRADED_GROUP,
        description=DEFAULT_ROUTER_DEGRADED_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )


def raise_active_drain_alarm(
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
        alarm_type=ACTIVE_DRAIN_TYPE,
        severity=SEVERITY_WARNING,
        resource=resource,
        kind=ACTIVE_DRAIN_KIND,
        group=ACTIVE_DRAIN_GROUP,
        description=ACTIVE_DRAIN_DESCRIPTION,
        ns=ns,
        probable_cause=probable_cause,
        remedial_action=remedial_action,
        jspath=jspath,
        parent_alarm=parent_alarm,
        targets_affected=targets_affected,
        additional_text=additional_text,
    )

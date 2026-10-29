#!/usr/bin/env python3
# Service Tenancy checks for cross-namespace use of Platform Interfaces and nodes (dev build only).
# The Tenant resource is owned by the Service Tenancy app and lives in the Platform namespace.
import eda_common as eda
import eda_config as ecfg
import utils.exceptions as e
from services.intents.common.imports import interface as api_intf
from services.intents.common.utils import EdaUtils

TENANT_SCHEMA = eda.Schema(group='tenancy.dtrichards01.github.io', version='v1alpha1', kind='Tenant')
RANGE_POOLS = {'evi': 'tenancy-evi-pool', 'vni': 'tenancy-vni-pool', 'tunnelIndex': 'tenancy-tunnel-index-pool'}


def get_tenant(platform_ns, tenant_ns):
    try:
        tenants = ecfg.list_crs(schema=TENANT_SCHEMA, filter=[], label_filter=[], ns=platform_ns) or []
    except Exception:
        tenants = []
    for t in tenants:
        if (t.get('spec') or {}).get('tenantNamespace') == tenant_ns:
            return t
    raise e.InvalidInput(f'namespace {tenant_ns} has no Tenant in {platform_ns}; '
                         f'ask the Platform team to onboard it before using {platform_ns} resources')


def _vlan_segments(vlan_id):
    if vlan_id in (None, '', 'null', 'untagged'):
        return None
    if vlan_id == 'any':
        raise e.InvalidInput('vlanID "any" is not allowed on a Platform Interface')
    return EdaUtils.parse_and_validate_vlan_segments(vlan_id)


def _selector_matches(selector, labels):
    for expr in selector:
        key, _, value = expr.partition('=')
        if labels.get(key.strip()) != value.strip():
            return False
    return True


def _grant_matches(grant, interface, labels):
    if grant.get('interface'):
        return grant['interface'] == interface
    selector = grant.get('interfaceSelector') or []
    return len(selector) > 0 and _selector_matches(selector, labels)


def _vlans_allowed(grant, segments):
    if segments is None:
        return grant.get('untagged') is True
    allowed = EdaUtils.parse_and_validate_vlan_segments(grant['vlans']) if grant.get('vlans') else []
    for lo, hi in segments:
        if not any(a_lo <= lo and hi <= a_hi for a_lo, a_hi in allowed):
            return False
    return True


def check_interface_grant(platform_ns, tenant_ns, interface, vlan_id):
    tenant = get_tenant(platform_ns, tenant_ns)
    if_cr = ecfg.get_cr(schema=api_intf.INTERFACE_SCHEMA, name=interface, ns=platform_ns)
    if not if_cr:
        raise e.MissingDependency('Interface', interface)
    labels = (if_cr.get('metadata') or {}).get('labels') or {}
    segments = _vlan_segments(vlan_id)
    grants = [g for g in (tenant['spec'].get('interfaces') or []) if _grant_matches(g, interface, labels)]
    if not grants:
        raise e.InvalidInput(f'Interface {interface} in {platform_ns} is not granted to tenant {tenant_ns}')
    if not any(_vlans_allowed(g, segments) for g in grants):
        wanted = 'untagged' if segments is None else f'vlanID {vlan_id}'
        raise e.InvalidInput(f'{wanted} on Interface {interface} is not granted to tenant {tenant_ns}')


def check_allocations(platform_ns, tenant_ns, bd_cr_obj, allocations):
    tenant = get_tenant(platform_ns, tenant_ns)
    if bd_cr_obj.spec.import_target is not None or bd_cr_obj.spec.export_target is not None:
        raise e.InvalidInput(f'BridgeDomain {bd_cr_obj.metadata.name}: explicit route targets are not allowed '
                             f'on {platform_ns} nodes; they are derived from the tenant EVI')
    ranges = tenant['spec'].get('ranges') or {}
    for key, pool in RANGE_POOLS.items():
        value = allocations.get(key)
        if value is None:
            continue
        r = ranges.get(key) or {}
        start, size = r.get('start'), r.get('size')
        if start is None or size is None or not (start <= int(value) < start + size):
            raise e.InvalidInput(f'{key} {value} is outside tenant {tenant_ns} range; '
                                 f'use pool {pool} in {tenant_ns}')

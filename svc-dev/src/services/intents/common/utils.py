#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
from utils.schema import CONFIG_SCHEMA
import json
import utils.exceptions as e
import utils.schema as s
import utils.ip as iputils
from utils.log import log_msg
from utils.state import get_state_params
from filters.intents.common.filterutils import FilterUtils
import qos.intents.common.common as qos_com
from common.constants import DEFAULT_VXLAN_IF_INDEX, SCOPE_GLOBAL, DEFAULT_RD, ES_INDEX_POOL
from common.constants import KEY_SEPARATOR, SUBIF_POOL, PLATFORM_SRL_7215IXSA1
from services.intents.topolink import TopoLink
from services.intents.topolink.constants import ENUM_TYPE_INTERSWITCH
import interfaces.intents.common.utils as ifutils
from common.metadata import Y_METADATA, Y_NAME
from common.alarm_constants import VXLAN_INTF_DOWN, ROUTED_INTF_DOWN, ROUTED_INTF_DEGRADED, IRB_INTF_DOWN, IRB_INTF_DEGRADED
import services.alarms.pysrc.alarms as afunc
from services.intents.common.imports import (
    bridgedomain as api_bridgedomain,
    bridgedomaindeployment as api_bridgedomaindepl,
    router as api_router,
    routerdeployment as api_routerdepl,
    bridgeinterface as api_bridgeintf,
    vlan as api_vlan,
    routedinterface as api_routedintf,
    irbinterface as api_irbintf,
    servicescommon as api_servicescom,
    filter as api_filter,
    filterdeployment as api_filterdepl,
    ingresspolicy as api_ingrplcy,
    egresspolicy as api_egrplcy,
    interface as api_intf,
    interfacestate as api_intfstate,
    systeminterfacestate as api_sysintfstate,
    rp_policydeployment as api_rpplcydepl,
    routerinterconnect as api_rtrintc,
    bridgedomaininterconnect as api_bdintc,
    api_defaultrouter,
    api_defaultloopbackinterface,
)


def normalize_ipv6_ip_prefix_for_device_config(ip_prefix: str) -> str:
    """Compress IPv6 in CIDR or plain address strings before southbound config; IPv4 unchanged (lowered)."""
    if ip_prefix is None:
        return ip_prefix
    if '/' in ip_prefix:
        addr_part, plen = ip_prefix.rsplit('/', 1)
    else:
        addr_part, plen = ip_prefix, None
    if addr_part and iputils.is_ipv6(addr_part):
        compressed = iputils.compress_ipv6_address(addr_part)
        if plen is not None:
            return f'{compressed}/{plen}'
        return compressed
    return ip_prefix.lower()


OUI_FOR_ES = "FE:2F:AB"
TAG_OPER_STATE = 'operationalState'
TAG_OPER_DOWN_REASON = 'operDownReason'
TAG_SUBINTF_OPER_STATE = 'subintfOperState'
TAG_PARENT_ALARMS = 'parentAlarms'
TAG_SUBINTF_OPER_DOWN_REASON = 'subintfOperDownReason'
TAG_SUBINTF_JSPATH = 'subintf_jspath'
TAG_JSPATH = 'jspath'
TAG_LAST_CHANGE = 'lastChange'

KEY_ALL_NODES = '**'
V4_ADDR_MAP = 'v4AddrMap'
V6_ADDR_MAP = 'v6AddrMap'
# PRI_ADDR_MAP = 'primaryAddrMap'
V4_ADDRS = 'v4Addrs'
V6_ADDRS = 'v6Addrs'
IRB_NODES = 'irbNodes'


SUBIF_DEFAULT = 4097
SUBIF_ANY = 4095
SUBIF_UNTAGGED = 4096

SUBIF_IDX_POOL_ANNOTATION = 'virtualnetworks.services.eda.nokia.com/subif-index-pool'

LABEL_ANYCAST_VTEP = 'interfaces.eda.nokia.com/anycast-vtep'
LABEL_ANYCAST_VTEP_POOL = 'interfaces.eda.nokia.com/anycast-vtep-pool'

ENUM_OPER_STATE_UP = 'up'
ENUM_OPER_STATE_DOWN = 'down'
ENUM_OPER_STATE_DEGRADED = 'degraded'
ENUM_OPER_STATE_UNKNOWN = 'unknown'

OPER_STATE_TO_ENUM = {
    ENUM_OPER_STATE_UP: api_rtrintc.ENUM_ROUTERINTERCONNECTSTATUS_OPERATIONAL_STATE_UP,
    ENUM_OPER_STATE_DOWN: api_rtrintc.ENUM_ROUTERINTERCONNECTSTATUS_OPERATIONAL_STATE_DOWN,
    ENUM_OPER_STATE_DEGRADED: api_rtrintc.ENUM_ROUTERINTERCONNECTSTATUS_OPERATIONAL_STATE_DEGRADED,
    ENUM_OPER_STATE_UNKNOWN: api_rtrintc.ENUM_ROUTERINTERCONNECTSTATUS_OPERATIONAL_STATE_UNKNOWN
}

SRL23_FILTER_TAGS = {
    api_filter.ENUM_ENTRY_TYPE_IPV4: 'ipv4-filter',
    api_filter.ENUM_ENTRY_TYPE_IPV6: 'ipv6-filter',
    api_filter.ENUM_ENTRY_TYPE_MAC: 'mac-filter'
}

SRL_QOS_TAGS = {
    api_ingrplcy.ENUM_ENTRY_TYPE_IPV4: 'ipv4-policy',
    api_ingrplcy.ENUM_ENTRY_TYPE_IPV6: 'ipv6-policy',
    api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P: 'dot1p-policy',
    api_ingrplcy.ENUM_ENTRY_TYPE_DSCP: 'dscp-policy'
}

SRL_MAC_DD_ACTION = {
    api_bridgedomain.ENUM_MACDUPLICATIONDETECTION_ACTION_BLACKHOLE: 'blackhole',
    api_bridgedomain.ENUM_MACDUPLICATIONDETECTION_ACTION_OPERDOWN: 'oper-down',
    api_bridgedomain.ENUM_MACDUPLICATIONDETECTION_ACTION_STOPLEARNING: 'stop-learning',
    api_bridgeintf.ENUM_BRIDGEINTERFACESPEC_MAC_DUPLICATION_DETECTION_ACTION_BRIDGEDOMAINACTION: 'use-net-instance-action'
}

SRL_LEARNUNSOLICITED = {
    api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_DISABLED: 'none',
    api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_ALL: 'both',
    api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_GLOBAL: 'global',
    api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_LINKLOCAL: 'link-local'
}

SROS_FILTER_TAGS = {
    api_filter.ENUM_ENTRY_TYPE_IPV4: 'ip',
    api_filter.ENUM_ENTRY_TYPE_IPV6: 'ipv6',
    api_filter.ENUM_ENTRY_TYPE_MAC: 'mac'
}

AFI_SAFI_NAMES = {
    'ipv4unicast': 'ipv4-unicast',
    'ipv6unicast': 'ipv6-unicast',
    'l2vpnevpn': 'evpn',
}

SROS_AFI_SAFI_NAMES = {
    'ipv4unicast': 'ipv4',
    'ipv6unicast': 'ipv6'
}

DHCPV4_OPTIONS = {
    'CircuitID': 'circuit-id',
    'RemoteID': 'remote-id',
}
DHCPV6_OPTIONS = {
    'RemoteID': 'remote-id',
    'InterfaceID': 'interface-id',
    'ClientLinkLayerAddress': 'client-link-layer-address',
}

SROS_DHCPV4_OPTIONS_VAL = {
    'CircuitID': {'sap-id': '[null]'},
    'RemoteID': {'mac': '[null]'},
    'InterfaceID': {'sap-id': '[null]'},
}

SROS_DHCPV6_OPTIONS_VAL = {
    'RemoteID': True,
    'InterfaceID': {'sap-id': '[null]'}
}

VNET_LABEL = 'services.eda.nokia.com/virtualnetwork'

SRL_TUNNEL_TYPES = {
    api_bridgedomain.ENUM_TUNNELTYPE_LDP: 'ldp',
    api_bridgedomain.ENUM_TUNNELTYPE_RSVP: 'rsvp',
    api_bridgedomain.ENUM_TUNNELTYPE_BGP: 'bgp',
    api_bridgedomain.ENUM_TUNNELTYPE_SR_ISIS: 'sr-isis',
    api_bridgedomain.ENUM_TUNNELTYPE_SR_OSPFV2: 'sr-ospfv2',
    api_bridgedomain.ENUM_TUNNELTYPE_SR_OSPFV3: 'sr-ospfv3'
}

SROS_TUNNEL_TYPES = {
    api_bridgedomain.ENUM_TUNNELTYPE_LDP: 'ldp',
    api_bridgedomain.ENUM_TUNNELTYPE_RSVP: 'rsvp',
    api_bridgedomain.ENUM_TUNNELTYPE_BGP: 'bgp',
    api_bridgedomain.ENUM_TUNNELTYPE_SR_ISIS: 'sr-isis',
    api_bridgedomain.ENUM_TUNNELTYPE_SR_OSPFV2: 'sr-ospf',
    api_bridgedomain.ENUM_TUNNELTYPE_SR_OSPFV3: 'sr-ospf3'
}

DEFAULT_ECMP = 8
BGP_INSTANCE_ID_1 = 1
BGP_INSTANCE_ID_2 = 2


CONNECTION_PROFILE_ID_POOL_NAME = "connection-profile-id-pool"


class DCIInfo:
    def __init__(self, domain_id: str | None = None):
        self.domain_id = domain_id


class SrosUtils:
    @staticmethod
    def build_ipv6_router_adv_config(v6_params: api_servicescom.IPv6Parameters):
        rtr_adv_cfg = {}
        if v6_params is not None and v6_params.router_advertisement is not None:
            rtr_adv_cfg = {
                'admin-state': 'enable' if v6_params.router_advertisement.enabled is True else 'disable',
                'current-hop-limit': v6_params.router_advertisement.current_hop_limit,
                'managed-configuration': v6_params.router_advertisement.managed_configuration_flag,
                'max-advertisement-interval': v6_params.router_advertisement.max_advertisement_interval_seconds,
                'min-advertisement-interval': v6_params.router_advertisement.min_advertisement_interval_seconds,
                'other-stateful-configuration': v6_params.router_advertisement.other_configuration_flag,
                'reachable-time': v6_params.router_advertisement.reachable_time_ms,
                'retransmit-time': v6_params.router_advertisement.retransmit_time_ms,
                'router-lifetime': v6_params.router_advertisement.router_lifetime_seconds,
            }

            if v6_params.router_advertisement.ip_mtu is not None:
                rtr_adv_cfg['mtu'] = v6_params.router_advertisement.ip_mtu

            if v6_params.router_advertisement.prefixes is not None:
                prefixes = rtr_adv_cfg.setdefault('prefix', [])
                for prefix in v6_params.router_advertisement.prefixes:
                    pfx_cfg = {
                        'ipv6-prefix': normalize_ipv6_ip_prefix_for_device_config(prefix.prefix)
                    }
                    if prefix.autonomous_flag is not None:
                        pfx_cfg['autonomous'] = prefix.autonomous_flag
                    if prefix.on_link_flag is not None:
                        pfx_cfg['on-link'] = prefix.on_link_flag
                    if prefix.preferred_lifetime_seconds is not None:
                        pfx_cfg['preferred-lifetime'] = prefix.preferred_lifetime_seconds
                    if prefix.valid_lifetime_seconds is not None:
                        pfx_cfg['valid-lifetime'] = prefix.valid_lifetime_seconds
                    prefixes.append(pfx_cfg)
        return rtr_adv_cfg

    @staticmethod
    def get_afi_safi_name(norm_name):
        return SROS_AFI_SAFI_NAMES.get(norm_name, None)

    @staticmethod
    def get_subif_ipv4_config(v4_addresses, bfd_obj: api_servicescom.BFD, l3proxyarpnd_obj: api_routedintf.L3ProxyARPND, hostroute_obj: api_servicescom.HostRoutes, v4_params: api_servicescom.IPv4Parameters, subif_cfg):
        ip_addresses_conf = {}
        if v4_addresses is not None and len(v4_addresses) > 0:
            if bfd_obj is not None:
                if bfd_obj.ttl is not None:
                    raise e.InvalidInput('ttl is not supported under BFD on SROS platforms')
                bfd_cfg = {
                    'transmit-interval': bfd_obj.desired_min_transmit_int_ms,
                    'multiplier': bfd_obj.detection_multiplier,
                    'receive': bfd_obj.required_min_receive_int_ms,
                    'admin-state': 'disable'
                }
                # configure echo-receive only if its > 0
                if bfd_obj.required_min_echo_receive_int_ms is not None and bfd_obj.required_min_echo_receive_int_ms > 0:
                    bfd_cfg['echo-receive'] = bfd_obj.required_min_echo_receive_int_ms
                if bfd_obj.enabled:
                    bfd_cfg['admin-state'] = 'enable'
                ip_addresses_conf['bfd'] = bfd_cfg
            vrrp_backup_addrs = []
            for address in v4_addresses:
                parts = address.ip_prefix.split('/')
                add_cfg = {
                    'address': parts[0],
                    'prefix-length': parts[1]
                }
                if hasattr(address, 'anycast') and address.anycast is not None and address.anycast is True:
                    vrrp_backup_addrs.append(parts[0])

                if address.primary and ip_addresses_conf.get('primary', None) is None:
                    ip_addresses_conf['primary'] = add_cfg
                else:
                    sec_addr = ip_addresses_conf.setdefault('secondary', [])
                    sec_addr.append(add_cfg)

            if len(vrrp_backup_addrs) > 0:
                ip_addresses_conf['vrrp'] = [{
                    "admin-state": "enable",
                    "backup": vrrp_backup_addrs,
                    "owner": True,
                    "passive": True,
                    "virtual-router-id": 1
                }]

            nd_cfg = {}
            if l3proxyarpnd_obj is not None and l3proxyarpnd_obj.proxy_arp is True:
                nd_cfg['local-proxy-arp'] = True

            # irb interface and routedInterface has different structure for host route populate
            # dynamic, static, evpn can be boolean or object
            if hostroute_obj is not None:
                if hostroute_obj.dynamic is not None and hostroute_obj.dynamic.populate is True:
                    host_rt_cfg = nd_cfg.setdefault('host-route', {'populate': []})
                    host_rt_cfg['populate'].append({
                        'route-type': 'dynamic'
                    })
                if hostroute_obj.static is not None and hostroute_obj.static.populate is True:
                    host_rt_cfg = nd_cfg.setdefault('host-route', {'populate': []})
                    host_rt_cfg['populate'].append({
                        'route-type': 'static'
                    })
                if hostroute_obj.evpn is not None and hostroute_obj.evpn.populate is True:
                    host_rt_cfg = nd_cfg.setdefault('host-route', {'populate': []})
                    host_rt_cfg['populate'].append({
                        'route-type': 'evpn'
                    })
            if v4_params is not None and v4_params.learn_unsolicited_arp is not None and v4_params.learn_unsolicited_arp == api_servicescom.ENUM_IPV4PARAMETERS_LEARN_UNSOLICITED_ARP_ENABLED:
                nd_cfg['learn-unsolicited'] = True

            if v4_params is not None and v4_params.arp_timeout_seconds is not None:
                nd_cfg['timeout'] = v4_params.arp_timeout_seconds

            if len(nd_cfg) > 0:
                ip_addresses_conf['neighbor-discovery'] = nd_cfg

            # ipv4Params
            if v4_params is not None and v4_params.directed_broadcast is not None:
                ip_addresses_conf['allow-directed-broadcasts'] = v4_params.directed_broadcast

        if len(ip_addresses_conf) > 0:
            subif_cfg['ipv4'] = ip_addresses_conf

    @staticmethod
    def is_host_route_populate(host_route_populate_obj):
        if isinstance(host_route_populate_obj, bool):  # irb-interface case ..
            return bool(host_route_populate_obj)
        elif hasattr(host_route_populate_obj, 'populate'):  # routed-interface case ..
            return bool(host_route_populate_obj.populate)
        return False

    @staticmethod
    def get_subif_ipv6_config(v6_addresses, bfd_obj: api_servicescom.BFD, l3proxyarpnd_obj: api_routedintf.L3ProxyARPND, hostroute_obj: api_servicescom.HostRoutes, v6_params: api_servicescom.IPv6Parameters, subif_cfg):
        ip_addresses_conf = {}
        has_ipv6_addresses = v6_addresses is not None and len(v6_addresses) > 0
        has_router_adv_cfg = v6_params is not None and v6_params.router_advertisement is not None
        if has_ipv6_addresses:
            p_cnt = 0
            s_cnt = len(v6_addresses)
            v6_address = []
            vrrp_backup_addrs = []
            for address in v6_addresses:
                norm_pfx = normalize_ipv6_ip_prefix_for_device_config(address.ip_prefix)
                addr_part, plen = norm_pfx.rsplit('/', 1)
                add_cfg = {
                    'ipv6-address': addr_part,
                    'prefix-length': plen
                }
                v6_address.append(add_cfg)
                if hasattr(address, 'anycast') and address.anycast is not None and address.anycast is True:
                    vrrp_backup_addrs.append(addr_part)
                    add_cfg['duplicate-address-detection'] = False

                if address.primary:
                    p_cnt = p_cnt + 1
                    add_cfg['primary-preference'] = p_cnt
                else:
                    add_cfg['primary-preference'] = s_cnt
                    s_cnt = s_cnt - 1
            ip_addresses_conf['address'] = v6_address
            if len(vrrp_backup_addrs) > 0:
                ip_addresses_conf['vrrp'] = [{
                    "admin-state": "enable",
                    "backup": vrrp_backup_addrs,
                    "owner": True,
                    "passive": True,
                    "virtual-router-id": 1
                }]

            nd_cfg = {}

            if l3proxyarpnd_obj is not None and l3proxyarpnd_obj.proxy_nd is True:
                nd_cfg['local-proxy-nd'] = True

            if hostroute_obj is not None:
                if hostroute_obj.dynamic is not None and hostroute_obj.dynamic.populate is True:
                    host_rt_cfg = nd_cfg.setdefault('host-route', {'populate': []})
                    host_rt_cfg['populate'].append({
                        'route-type': 'dynamic'
                    })
                if hostroute_obj.static is not None and hostroute_obj.static.populate is True:
                    host_rt_cfg = nd_cfg.setdefault('host-route', {'populate': []})
                    host_rt_cfg['populate'].append({
                        'route-type': 'static'
                    })
                if hostroute_obj.evpn is not None and hostroute_obj.evpn.populate is True:
                    host_rt_cfg = nd_cfg.setdefault('host-route', {'populate': []})
                    host_rt_cfg['populate'].append({
                        'route-type': 'evpn'
                    })

            if v6_params is not None and v6_params.learn_unsolicited_na is not None and v6_params.learn_unsolicited_na != api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_DISABLED:
                nd_cfg['learn-unsolicited'] = SRL_LEARNUNSOLICITED[v6_params.learn_unsolicited_na]

            if len(nd_cfg) > 0:
                ip_addresses_conf['neighbor-discovery'] = nd_cfg

        if has_ipv6_addresses or has_router_adv_cfg:
            if bfd_obj is not None:
                if bfd_obj.ttl is not None:
                    raise e.InvalidInput('ttl is not supported under BFD on SROS platforms')
                bfd_cfg = {
                    'transmit-interval': bfd_obj.desired_min_transmit_int_ms,
                    'multiplier': bfd_obj.detection_multiplier,
                    'receive': bfd_obj.required_min_receive_int_ms,
                    'admin-state': 'disable'
                }
                # configure echo-receive only if its > 0
                if bfd_obj.required_min_echo_receive_int_ms is not None and bfd_obj.required_min_echo_receive_int_ms > 0:
                    bfd_cfg['echo-receive'] = bfd_obj.required_min_echo_receive_int_ms
                if bfd_obj.enabled:
                    bfd_cfg['admin-state'] = 'enable'
                ip_addresses_conf['bfd'] = bfd_cfg

        if len(ip_addresses_conf) > 0 or has_router_adv_cfg:
            subif_cfg['ipv6'] = ip_addresses_conf

    @staticmethod
    def add_ingress_egress_config(configs, path, filter_tag='filter', ingress_ref_map={}, egress_ref_map={}):
        cfg = {}

        # ingress filters
        for finfo in ingress_ref_map.get('filters', []):
            sap_ingress = cfg.setdefault('ingress', {})
            sap_ingress_filter = sap_ingress.setdefault(filter_tag, {})
            fname = finfo.get('name')
            for ftype in finfo.get('types', []):
                sr_tag = SROS_FILTER_TAGS[ftype]
                if sap_ingress_filter.get(sr_tag, None) is not None:  # pragma: no cover
                    raise e.InvalidInput(f'Multiple {ftype} filter references is not supported on SROS platforms')
                sap_ingress_filter[sr_tag] = fname

        # egress filters
        for finfo in egress_ref_map.get('filters', []):
            sap_egress = cfg.setdefault('egress', {})
            sap_egress_filter = sap_egress.setdefault(filter_tag, {})
            fname = finfo.get('name')
            for ftype in finfo.get('types', []):
                sr_tag = SROS_FILTER_TAGS[ftype]
                if sap_egress_filter.get(sr_tag, None) is not None:  # pragma: no cover
                    raise e.InvalidInput(f'Multiple {ftype} filter references is not supported on SROS platforms')
                sap_egress_filter[sr_tag] = fname

        # ingress policy
        ingress_policies = ingress_ref_map.get('ingressPolicy', [])
        if len(ingress_policies) > 1:
            raise e.InvalidInput('Multiple qos sap-ingress references is not supported on SROS platforms')
        elif len(ingress_policies) == 1:
            sap_ingress = cfg.setdefault('ingress', {})
            sap_ingress['qos'] = {
                "sap-ingress": {
                    "policy-name": ingress_policies[0]
                }
            }

        # egress policy
        egress_policies = egress_ref_map.get('egressPolicy', [])
        if len(egress_policies) > 1:
            raise e.InvalidInput('Multiple qos sap-egress references is not supported on SROS platforms')
        elif len(egress_policies) == 1:
            sap_egress = cfg.setdefault('egress', {})
            sap_egress['qos'] = {
                "sap-egress": {
                    "policy-name": egress_policies[0]
                }
            }

        if len(cfg) > 0:
            log_msg(path, dict=cfg)
            configs.append({
                "path": path,
                "config": json.dumps(cfg),
                "operation": "Update"
            })

    @staticmethod
    def get_tunnel_type_name(tunnel_type: str):
        return SROS_TUNNEL_TYPES.get(tunnel_type, tunnel_type)

    @staticmethod
    def set_sap_id(vlan_id: str, intf_name: str, node_name: str, alloc_key: str, sap_config: dict) -> tuple:
        """Set sap_config['sap-id'] for the given vlan_id on an SROS node.

        For range or comma-separated VLANs a connection-profile is allocated and
        sap-id is set to ``{intf_name}:cp-{cp_id}``.  Returns ``(cp_config_entry,
        cp_id)`` so the caller can append the config entry and store the id.

        For simple VLANs (single digit, any, untagged, null) sap-id is set
        directly and ``(None, None)`` is returned.
        """
        is_comma_list = ',' in vlan_id
        vlan_strs = [v.strip() for v in vlan_id.split(',')] if is_comma_list else [vlan_id]
        has_range = any('-' in vid or (is_comma_list and vid.isdigit()) for vid in vlan_strs)
        if has_range:
            cp_pool = ecfg.Pool(
                name=CONNECTION_PROFILE_ID_POOL_NAME,
                scope=node_name,
                type=ecfg.Pool.TYPE_INDEX,
            )
            cp_id = cp_pool.alloc(alloc_key)
            log_msg(f'Got connection-profile-id for {alloc_key} on {node_name}: {cp_id}')
            qtag_ranges = []
            for vid in vlan_strs:
                if '-' in vid:
                    lo, hi = vid.split('-')
                    qtag_ranges.append({'start': int(lo), 'end': int(hi)})
                elif vid.isdigit():
                    qtag_ranges.append({'start': int(vid), 'end': int(vid)})
            cp_config_entry = {
                'path': f'.configure.connection-profile.vlan{{.connection-profile-id=={cp_id}}}',
                'config': json.dumps({'qtag-range': qtag_ranges}),
                'operation': 'Create',
            }
            sap_config['sap-id'] = f'{intf_name}:cp-{cp_id}'
            return cp_config_entry, cp_id

        for vid in vlan_strs:
            if vid.isdigit():
                sap_config['sap-id'] = f'{intf_name}:{vid}'
            elif vid == 'any':
                sap_config['sap-id'] = f'{intf_name}:*'
            elif vid == 'untagged':
                sap_config['sap-id'] = f'{intf_name}:0'
            elif vid == 'null':
                sap_config['sap-id'] = f'{intf_name}'
        return None, None


# Platforms whose SRL YANG schema lacks srl_feat:anycast-gw.
# Authoritative source: srlinux/platform/feature_flags.yaml line 835
#   anycast_gw featureExpr: irb_interface && (anycast_gw_td || anycast_gw_fpcx ||
#                            anycast_gw_vsrl || anycast_gw_dnx || anycast_gw_thx || anycast_gw_wh3p)
# AC5x (7215 IXS-A1) is absent from all sub-features.
_SRL_NO_ANYCAST_GW_PLATFORMS: frozenset[str] = frozenset({PLATFORM_SRL_7215IXSA1})


class SrlUtils:
    @staticmethod
    def supports_anycast_gw(node_platform: str | None) -> bool:
        """Return False for platforms that do not implement srl_feat:anycast-gw."""
        if not node_platform:
            return True  # unknown platform: preserve existing behavior
        return node_platform not in _SRL_NO_ANYCAST_GW_PLATFORMS

    @staticmethod
    def build_ipv6_router_adv_config(v6_params: api_servicescom.IPv6Parameters):
        rtr_adv_cfg = {}
        if v6_params is not None and v6_params.router_advertisement is not None:
            rtr_role = rtr_adv_cfg.setdefault('router-role', {
                'admin-state': 'enable' if v6_params.router_advertisement.enabled is True else 'disable',
                'current-hop-limit': v6_params.router_advertisement.current_hop_limit,
                'managed-configuration-flag': v6_params.router_advertisement.managed_configuration_flag,
                'max-advertisement-interval': v6_params.router_advertisement.max_advertisement_interval_seconds,
                'min-advertisement-interval': v6_params.router_advertisement.min_advertisement_interval_seconds,
                'other-configuration-flag': v6_params.router_advertisement.other_configuration_flag,
                'reachable-time': v6_params.router_advertisement.reachable_time_ms,
                'retransmit-time': v6_params.router_advertisement.retransmit_time_ms,
                'router-lifetime': v6_params.router_advertisement.router_lifetime_seconds,
            })

            if v6_params.router_advertisement.ip_mtu is not None:
                rtr_role['ip-mtu'] = v6_params.router_advertisement.ip_mtu

            if v6_params.router_advertisement.prefixes is not None:
                prefixes = rtr_role.setdefault('prefix', [])
                for prefix in v6_params.router_advertisement.prefixes:
                    pfx_cfg = {
                        'ipv6-prefix': normalize_ipv6_ip_prefix_for_device_config(prefix.prefix)
                    }
                    if prefix.autonomous_flag is not None:
                        pfx_cfg['autonomous-flag'] = prefix.autonomous_flag
                    if prefix.on_link_flag is not None:
                        pfx_cfg['on-link-flag'] = prefix.on_link_flag
                    if prefix.preferred_lifetime_seconds is not None:
                        pfx_cfg['preferred-lifetime'] = prefix.preferred_lifetime_seconds
                    if prefix.valid_lifetime_seconds is not None:
                        pfx_cfg['valid-lifetime'] = prefix.valid_lifetime_seconds
                    prefixes.append(pfx_cfg)
        return rtr_adv_cfg

    @staticmethod
    def build_address_config(ip_addresses, anycast=False, anycast_supported_platform=True):
        """Build a list of address config dicts for SRL subinterface IP configuration.

        When anycast_supported_platform is False (e.g. 7215 IXS-A1 lacking srl_feat:anycast-gw),
        anycast-gw is suppressed at the address level regardless of per-address anycast flags.
        """
        ip_addresses_conf = []
        if ip_addresses is not None and len(ip_addresses) > 0:
            for address in ip_addresses:
                add_cfg = {'ip-prefix': normalize_ipv6_ip_prefix_for_device_config(address.ip_prefix)}
                if address.primary:
                    add_cfg['primary'] = ''
                if anycast_supported_platform:
                    # check if address has anycast property
                    if hasattr(address, 'anycast') and address.anycast is not None:
                        if address.anycast is True:
                            add_cfg['anycast-gw'] = True
                    elif anycast:
                        add_cfg['anycast-gw'] = True
                ip_addresses_conf.append(add_cfg)
        return ip_addresses_conf

    @staticmethod
    def get_router_intf_attachment_config(intf_name, router_name, operation, ni_type=None):
        # router attachment.
        ni_cfg = {
            'interface': [{
                'name': intf_name
            }]
        }
        if ni_type:
            ni_cfg['type'] = ni_type

        return {"path": f'.network-instance{{.name=="{router_name}"}}',
                "config": json.dumps(ni_cfg),
                "operation": operation}

    @staticmethod
    def get_vxlan_if_config(tunnel_index, vni, type):
        ti_config = {
            'vxlan-interface': [{
                'index': tunnel_index,
                'type': type,
                'ingress': {
                    'vni': vni
                },
                'egress': {
                    'source-ip': 'use-system-ipv4-address'
                }
            }]
        }
        return {"path": f'.tunnel-interface{{.name=="vxlan{DEFAULT_VXLAN_IF_INDEX}"}}',
                "config": json.dumps(ti_config),
                "operation": "Create"}

    @staticmethod
    def add_intf_bfd_cfg(ifname, bfd_obj: api_servicescom.BFD, configs):
        bfd_config = {
            'admin-state': 'enable' if bfd_obj.enabled else 'disable',
            'desired-minimum-transmit-interval': bfd_obj.desired_min_transmit_int_ms * 1000,
            'detection-multiplier': bfd_obj.detection_multiplier,
            'required-minimum-receive': bfd_obj.required_min_receive_int_ms * 1000
        }
        # configure echo-receive only if its > 0
        if bfd_obj.required_min_echo_receive_int_ms is not None and bfd_obj.required_min_echo_receive_int_ms > 0:
            bfd_config['minimum-echo-receive-interval'] = bfd_obj.required_min_echo_receive_int_ms * 1000

        if bfd_obj.ttl is not None:
            bfd_config['max-hop-count'] = bfd_obj.ttl

        configs.append({'path': '.bfd',
                        'config': '{}',
                        'operation': 'Create'})
        configs.append({'path': f'.bfd.subinterface{{.id=="{ifname}"}}',
                        'config': json.dumps(bfd_config),
                        'operation': 'Create'})

    @staticmethod
    def get_afi_safi_name(norm_name):
        return AFI_SAFI_NAMES[norm_name]

    @staticmethod
    def get_subif_name(ifname, subif_index):
        return f'{ifname}.{subif_index}'

    @staticmethod
    def add_ingress_egress_config_23xx(configs, node_if_name, subif_index,
                                       ingress_ref_map={}, egress_ref_map={}):
        acl_cfg = {}
        qos_cfg = {}
        # ingress filters
        for finfo in ingress_ref_map.get('filters', []):
            subif_acl_input = acl_cfg.setdefault('input', {})
            fname = finfo.get('name')
            for ftype in finfo.get('types', []):
                input_filters = subif_acl_input.setdefault(SRL23_FILTER_TAGS[ftype], [])
                input_filters.append(fname)

        # egress filters
        mac_egress_filter = False
        for finfo in egress_ref_map.get('filters', []):
            subif_acl_input = acl_cfg.setdefault('output', {})
            fname = finfo.get('name')
            for ftype in finfo.get('types', []):
                output_filters = subif_acl_input.setdefault(SRL23_FILTER_TAGS[ftype], [])
                output_filters.append(fname)
                if ftype == api_filter.ENUM_ENTRY_TYPE_MAC:
                    mac_egress_filter = True
        if mac_egress_filter is True:
            acl_mac_egress = {
                'egress-mac-filtering': True
            }
            configs.append({
                "path": '.acl',
                "config": json.dumps(acl_mac_egress),
                "operation": "Update"
            })

        # ingress classifiers
        for cinfo in ingress_ref_map.get('classifiers', []):
            subif_qos_input = qos_cfg.setdefault('input', {})
            cname = cinfo.get('name')
            for ctype in cinfo.get('types', []):
                input_classifiers = subif_qos_input.setdefault('classifiers', {})
                if ctype in [api_ingrplcy.ENUM_ENTRY_TYPE_IPV4, api_ingrplcy.ENUM_ENTRY_TYPE_IPV6]:
                    multifield_clf = input_classifiers.setdefault('multifield', {})
                    multifield_clf[SRL_QOS_TAGS[ctype]] = f'{ctype.lower()}-{cname}'
                else:
                    input_classifiers[SRL_QOS_TAGS[ctype]] = cname

        # egress rewrite rules
        rw_cfg = {}
        if egress_ref_map.get('dot1pRewritePolicy', None):
            rw_cfg[SRL_QOS_TAGS[api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P]] = egress_ref_map.get('dot1pRewritePolicy')[0]
        if egress_ref_map.get('dscpRewritePolicy', None):
            rw_cfg[SRL_QOS_TAGS[api_ingrplcy.ENUM_ENTRY_TYPE_DSCP]] = egress_ref_map.get('dscpRewritePolicy')[0]
        if len(rw_cfg) > 0:
            qos_cfg['output'] = {'rewrite-rules': rw_cfg}

        intf_cfg = {}
        if len(acl_cfg) > 0:
            intf_cfg["acl"] = acl_cfg

        if len(qos_cfg) > 0:
            intf_cfg["qos"] = qos_cfg

        if len(intf_cfg) > 0:
            path = f'.interface{{.name=="{node_if_name}"}}.subinterface{{.index=={subif_index}}}'
            log_msg(path, dict=intf_cfg)
            configs.append({
                "path": path,
                "config": json.dumps(intf_cfg),
                "operation": "Update"
            })

    @staticmethod
    def add_ingress_egress_config_24xx(configs, node_if_name, subif_index, node_platform,
                                       ingress_ref_map={}, egress_ref_map={}):
        acl_cfg = {}
        qos_cfg = {}

        # ingress filters
        for finfo in ingress_ref_map.get('filters', []):
            input = acl_cfg.setdefault('input', {})
            input_filters = input.setdefault('acl-filter', [])
            fname = finfo.get('name')
            for ftype in finfo.get('types', []):
                input_filters.append({'name': fname, 'type': ftype.lower()})

        # egress filters
        mac_egress_filter = False
        for finfo in egress_ref_map.get('filters', []):
            output = acl_cfg.setdefault('output', {})
            output_filters = output.setdefault('acl-filter', [])
            fname = finfo.get('name')
            for ftype in finfo.get('types', []):
                output_filters.append({'name': fname, 'type': ftype.lower()})
                if ftype == api_filter.ENUM_ENTRY_TYPE_MAC:
                    mac_egress_filter = True
        if mac_egress_filter is True:
            acl_mac_egress = {
                'egress-mac-filtering': True
            }
            configs.append({
                "path": '.acl',
                "config": json.dumps(acl_mac_egress),
                "operation": "Update"
            })

        # ingress classifiers
        for cinfo in ingress_ref_map.get('classifiers', []):
            subif_qos_input = qos_cfg.setdefault('input', {})
            cname = cinfo.get('name')
            for ctype in cinfo.get('types', []):
                input_classifiers = subif_qos_input.setdefault('classifiers', {})
                if ctype in [api_ingrplcy.ENUM_ENTRY_TYPE_IPV4, api_ingrplcy.ENUM_ENTRY_TYPE_IPV6]:
                    clfs = input_classifiers.setdefault('classifier', [])
                    clfs.append({'type': ctype.lower(), 'name': f'{ctype.lower()}-{cname}'})
                else:
                    tags = qos_com.SrlUtils.get_qos_tags(node_platform=node_platform, entry_type=ctype)
                    for tag in tags:
                        input_classifiers[tag] = cname

        # ingress policers
        policers = ingress_ref_map.get('policers', [])
        if len(policers) > 1:
            raise e.InvalidInput('Multiple policer references is not supported')
        elif len(policers) == 1:
            subif_qos_input = qos_cfg.setdefault('input', {})
            subif_qos_input['policer-templates'] = {'policer-template': policers[0]}

        # egress rewrite rules
        rw_cfg = {}
        dot1p_names = egress_ref_map.get('dot1pRewritePolicy', [])
        if len(dot1p_names) > 1:
            raise e.InvalidInput('Multiple dot1pRewritePolicy references is not supported')
        elif len(dot1p_names) == 1:
            tags = qos_com.SrlUtils.get_qos_tags(node_platform=node_platform, entry_type=api_ingrplcy.ENUM_ENTRY_TYPE_DOT1P)
            for tag in tags:
                rw_cfg[tag] = dot1p_names[0]

        dscp_names = egress_ref_map.get('dscpRewritePolicy', [])
        if len(dscp_names) > 1:
            raise e.InvalidInput('Multiple dscpRewritePolicy references is not supported')
        elif len(dscp_names) == 1:
            tags = qos_com.SrlUtils.get_qos_tags(node_platform=node_platform, entry_type=api_ingrplcy.ENUM_ENTRY_TYPE_DSCP)
            for tag in tags:
                rw_cfg[tag] = dscp_names[0]

        if len(rw_cfg) > 0:
            qos_cfg['output'] = {'rewrite-rules': rw_cfg}

        subif_name = SrlUtils.get_subif_name(ifname=node_if_name, subif_index=subif_index)
        if len(acl_cfg) > 0:
            acl_cfg["interface-ref"] = {
                "interface": node_if_name,
                "subinterface": subif_index
            }
            path = f'.acl.interface{{.interface-id=="{subif_name}"}}'
            log_msg(path, dict=acl_cfg)
            configs.append({
                "path": path,
                "config": json.dumps(acl_cfg),
                "operation": "Create"
            })

        if len(qos_cfg) > 0:
            configs.append({
                "path": '.qos.interfaces',
                "config": json.dumps({}),
                "operation": "Create"
            })
            qos_cfg["interface-ref"] = {
                "interface": node_if_name,
                "subinterface": subif_index
            }
            path = f'.qos.interfaces.interface{{.interface-id=="{subif_name}"}}'
            log_msg(path, dict=qos_cfg)
            configs.append({
                "path": path,
                "config": json.dumps(qos_cfg),
                "operation": "Create"
            })

    @staticmethod
    def add_ipv4_params_config(v4_params: api_servicescom.IPv4Parameters, config: dict):
        if v4_params and v4_params.directed_broadcast is not None:
            config['allow-directed-broadcast'] = v4_params.directed_broadcast

    @staticmethod
    def get_subif_index(pool_name: str, intf_res_name: str, key: str):
        # get pool
        try:
            subif_pool_obj = ecfg.Pool(
                name=pool_name, scope=intf_res_name, type=ecfg.Pool.TYPE_INDEX)
            subif_index = subif_pool_obj.alloc(key)
            log_msg(
                f'subif index allocated from pool {pool_name} for {intf_res_name} with key {key} : {subif_index}')
            return subif_index
        except eda.InfrastructureError:  # pragma: no cover
            return None

    @staticmethod
    def get_mpls_service_dynamic_label_block_config():
        evpn_block_name = 'eda-default-system-evpn'
        network_instance_block_name = 'eda-default-networkinstance'
        evpn_imet_block_name = 'eda-default-evpn-imet'
        services_label_block_cfg = {
            'evpn': {
                'dynamic-label-block': evpn_block_name
            },
            'network-instance': {
                'dynamic-label-block': network_instance_block_name,
                'dynamic-evpn-inclusive-multicast-label-block': evpn_imet_block_name
            }
        }
        return [
            {
                'path': f'.system.mpls.label-ranges.dynamic{{.name=="{evpn_block_name}"}}',
                'config': json.dumps({
                    'start-label': 304000,
                    'end-label': 308096
                }),
                'operation': 'Create'
            },
            {
                'path': f'.system.mpls.label-ranges.dynamic{{.name=="{network_instance_block_name}"}}',
                'config': json.dumps({
                    'start-label': 310000,
                    'end-label': 314096
                }),
                'operation': 'Create'
            },
            {
                'path': f'.system.mpls.label-ranges.dynamic{{.name=="{evpn_imet_block_name}"}}',
                'config': json.dumps({
                    'start-label': 316000,
                    'end-label': 320096
                }),
                'operation': 'Create'
            },
            {
                'path': '.system.mpls.services',
                'config': json.dumps(services_label_block_cfg),
                'operation': 'Create'
            }]

    @staticmethod
    def get_tunnel_type_name(tunnel_type: str):
        return SRL_TUNNEL_TYPES.get(tunnel_type, tunnel_type)

    @staticmethod
    def get_ecmp_value(node_platform: str | None) -> int:
        if node_platform and 'IXR-H5' in node_platform:
            return 1
        return DEFAULT_ECMP

    @staticmethod
    def add_host_route_populate_cfg(host_route_populate: api_servicescom.HostRoutes, ip_cfg: dict, tag: str):
        """Populate host-route entries under ip_cfg[tag] from a HostRoutes object.

        tag is the ARP/ND key for the IP family: 'arp' (IPv4) or 'neighbor-discovery' (IPv6).
        datapathProgramming is included in each entry only when explicitly set (not None).
        """
        if host_route_populate is None:
            return
        arp_cfg = ip_cfg.setdefault(tag, {})
        for route_type, entry in (
            ('dynamic', host_route_populate.dynamic),
            ('static', host_route_populate.static),
            ('evpn', host_route_populate.evpn),
        ):
            if entry is not None and entry.populate is True:
                host_rt_cfg = arp_cfg.setdefault('host-route', {'populate': []})
                rtr_type_cfg = {'route-type': route_type}
                if entry.datapath_programming is not None:
                    rtr_type_cfg['datapath-programming'] = entry.datapath_programming
                host_rt_cfg['populate'].append(rtr_type_cfg)


_VLAN_MIN = 1
_VLAN_MAX = 4094
_VALID_VLAN_FORMAT_MSG = (
    'valid values: "pool", "any", "untagged", "null", '
    'integer or comma-separated list of ranges/integers, '
    'ex: "100", "10-20,25-30,350"'
)


class EdaUtils:
    @staticmethod
    def parse_and_validate_vlan_segments(vlan_id: str) -> list[tuple[int, int]]:
        """Parse a vlanID string into (start, end) pairs and validate each segment.

        Accepts a single integer, a range (``lo-hi``), or a comma-separated
        combination of integers and ranges (e.g. ``"10-20,50,100-110"``).
        Leading/trailing whitespace around each segment is ignored.

        Raises InvalidInput on format errors, out-of-range values, start > end,
        or overlapping ranges.
        """
        segments: list[tuple[int, int]] = []
        for part in (p.strip() for p in vlan_id.split(',')):
            if part.isdigit():
                v = int(part)
                segments.append((v, v))
            elif '-' in part:
                halves = part.split('-', 1)
                if not (halves[0].isdigit() and halves[1].isdigit()):
                    raise e.InvalidInput(f'invalid vlanID segment "{part}"; {_VALID_VLAN_FORMAT_MSG}')
                lo, hi = int(halves[0]), int(halves[1])
                if lo > hi:
                    raise e.InvalidInput(
                        f'invalid vlanID range "{part}": start ({lo}) must be <= end ({hi})')
                segments.append((lo, hi))
            else:
                raise e.InvalidInput(f'invalid vlanID segment "{part}"; {_VALID_VLAN_FORMAT_MSG}')

        for lo, hi in segments:
            if lo < _VLAN_MIN or hi > _VLAN_MAX:
                raise e.InvalidInput(
                    f'vlanID value out of range: {lo}-{hi} must be within {_VLAN_MIN}-{_VLAN_MAX}')

        sorted_segs = sorted(segments)
        for i in range(1, len(sorted_segs)):
            prev_lo, prev_hi = sorted_segs[i - 1]
            curr_lo, curr_hi = sorted_segs[i]
            if curr_lo <= prev_hi:
                raise e.InvalidInput(
                    f'vlanID ranges overlap: {prev_lo}-{prev_hi} and {curr_lo}-{curr_hi}')

        return segments

    @staticmethod
    def create_anycast_vtep_resources(if_state_obj, local_node: str):
        """Create a DefaultLoopbackInterface CR for the anycast VTEP loopback on local_node.

        Called by service intents (VLAN, BridgeInterface) when an MH LAG with
        vtepMode Anycast is part of the deployment.  All participating nodes call
        this method individually with their own local_node value.

        The method is idempotent: repeated calls with the same arguments produce
        the same CR.
        """
        mh = if_state_obj.spec.vtep if if_state_obj.spec else None
        if not mh or mh.mode != api_intf.ENUM_VTEPMODE_ANYCAST:
            return

        loopback_id = 255
        all_nodes = {m.node for m in if_state_obj.spec.members}
        other_nodes = sorted(n for n in all_nodes if n != local_node)

        di_name = 'avtep-' + '-'.join([local_node] + other_nodes)
        loopback_scope = f'{local_node}-loopback-{loopback_id}'
        subif_idx = SrlUtils.get_subif_index(
            pool_name=SUBIF_POOL,
            intf_res_name=loopback_scope,
            key=di_name,
        )
        cr_name = f'avtep-{local_node}-loopback-{loopback_id}-{subif_idx}'
        spec = {
            api_defaultloopbackinterface.constants.Y_NODE: local_node,
            api_defaultloopbackinterface.constants.Y_IPV4ADDRESSES: [f'{mh.anycast_vtep_ipv4}/32'],
            api_defaultloopbackinterface.constants.Y_INTERFACEINDEX: loopback_id,
            api_defaultloopbackinterface.constants.Y_SUBINTERFACEINDEX: subif_idx,
        }
        eda.update_cr(
            schema=api_defaultloopbackinterface.DEFAULTLOOPBACKINTERFACE_SCHEMA,
            name=cr_name,
            spec=spec,
            labels={
                LABEL_ANYCAST_VTEP: 'true',
                LABEL_ANYCAST_VTEP_POOL: mh.anycast_ipv4_pool,
            },
        )

    @staticmethod
    def create_rtr_policy_deployment(policy_name: str, node_name: str):
        policy_deployment_spec = {}
        policy_deployment_spec['node'] = node_name
        policy_deployment_spec['policy'] = policy_name
        eda.update_cr(
            schema=api_rpplcydepl.POLICYDEPLOYMENT_SCHEMA,
            name=f'policy-{policy_name}-node-{node_name}',
            spec=policy_deployment_spec)

    @staticmethod
    def get_aclqos_references(ingress=None, egress=None):
        ingress_ref_map = {}
        egress_ref_map = {}
        if ingress is not None:
            if ingress.filters is not None:
                for fname in ingress.filters:
                    filter_cr = ecfg.get_cr(schema=api_filter.FILTER_SCHEMA, name=fname)
                    if not filter_cr:  # pragma: no cover
                        raise e.MissingDependency('Filter', fname)
                    ftypes = FilterUtils.get_filter_types(cr=filter_cr)
                    filters = ingress_ref_map.setdefault('filters', [])
                    filters.append({'name': fname, 'types': ftypes})

            if ingress.qos_policies is not None:
                for cname in ingress.qos_policies:
                    iplcy_cr = ecfg.get_cr(schema=api_ingrplcy.INGRESSPOLICY_SCHEMA, name=cname)
                    if not iplcy_cr:  # pragma: no cover
                        raise e.MissingDependency('ingressPolicy', cname)
                    cr_obj = api_ingrplcy.IngressPolicy.from_input(iplcy_cr)
                    ig_policies = ingress_ref_map.setdefault('ingressPolicy', [])
                    ig_policies.append(cname)
                    if cr_obj.spec.classifier is not None and len(cr_obj.spec.classifier.entries) > 0:
                        ctypes = qos_com.QosUtils.get_classifier_types(cr=iplcy_cr)
                        classifiers = ingress_ref_map.setdefault('classifiers', [])
                        classifiers.append({'name': cname, 'types': ctypes})
                    if cr_obj.spec.policers is not None and len(cr_obj.spec.policers) > 0:
                        polciers = ingress_ref_map.setdefault('policers', [])
                        polciers.append(cname)

        if egress is not None:
            if egress.filters is not None:
                for fname in egress.filters:
                    filter_cr = ecfg.get_cr(schema=api_filter.FILTER_SCHEMA, name=fname)
                    if not filter_cr:  # pragma: no cover
                        raise e.MissingDependency('Filter', fname)
                    ftypes = FilterUtils.get_filter_types(cr=filter_cr)
                    filters = egress_ref_map.setdefault('filters', [])
                    filters.append({'name': fname, 'types': ftypes})

            if egress.qos_policies is not None:
                for cname in egress.qos_policies:
                    eplcy_cr = ecfg.get_cr(schema=api_egrplcy.EGRESSPOLICY_SCHEMA, name=cname)
                    if not eplcy_cr:  # pragma: no cover
                        raise e.MissingDependency('egressPolicy', cname)
                    cr_obj = api_egrplcy.EgressPolicy.from_input(eplcy_cr)
                    eg_policies = egress_ref_map.setdefault('egressPolicy', [])
                    eg_policies.append(cname)
                    if cr_obj.spec.dot1p_rewrite_policy is not None:
                        dot1p_polcies = egress_ref_map.setdefault('dot1pRewritePolicy', [])
                        dot1p_polcies.append(cname)
                    if cr_obj.spec.dscp_rewrite_policy is not None:
                        dscp_polcies = egress_ref_map.setdefault('dscpRewritePolicy', [])
                        dscp_polcies.append(cname)

        log_msg("ingress ref map", dict=ingress_ref_map)
        log_msg("egress ref map", dict=egress_ref_map)
        return (ingress_ref_map, egress_ref_map)

    @staticmethod
    def create_bridgedomain_deployment(bridgeDomain, node_name, bd_type=api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_DEFAULT, node_namespace=None):
        # create bridgedomaindeployment cr for node.
        spec = {
            'node': node_name,
            'bridgeDomain': bridgeDomain,
            'type': bd_type
        }
        if node_namespace:
            spec['nodeNamespace'] = node_namespace
        eda.update_cr(schema=api_bridgedomaindepl.BRIDGEDOMAINDEPLOYMENT_SCHEMA,
                      name=f'bdd-{bridgeDomain}-{node_name}',
                      spec=spec)

    @staticmethod
    def update_node_config(name, node_name, configs, config_ns=None, owner_ns=None):
        # Config CRs for a node in another namespace live in that namespace, named after the owner namespace.
        if not config_ns:
            eda.update_cr(schema=CONFIG_SCHEMA, name=name, spec={'node-endpoint': node_name, 'configs': configs})
            return
        eda.update_cr(schema=CONFIG_SCHEMA, name=f'{owner_ns}-{name}', ns=config_ns,
                      spec={'node-endpoint': node_name, 'configs': configs})

    @staticmethod
    def create_router_deployment(router_name, node_name):
        # create routerdeployment cr for node.
        eda.update_cr(schema=api_routerdepl.ROUTERDEPLOYMENT_SCHEMA,
                      name=f'rd-{router_name}-{node_name}',
                      spec={
                          'node': node_name,
                          'router': router_name
                      })

    @staticmethod
    def contains_filter_type(ingress_ref_map, egress_ref_map, filter_type):
        for finfo in ingress_ref_map.get('filters', []):
            if filter_type in finfo.get('types', []):
                return True

        for finfo in egress_ref_map.get('filters', []):
            if filter_type in finfo.get('types', []):
                return True

        return False

    @staticmethod
    def create_ingress_egress_deployments(ingress_ref_map, egress_ref_map, node_name):
        processed_filters = []
        # create ingress deployments
        for finfo in ingress_ref_map.get('filters', []):
            fname = finfo.get('name')
            FilterUtils.create_filter_deployment(name=fname, ftype=api_filterdepl.ENUM_FILTERDEPLOYMENTSPEC_FILTER_TYPE_FILTER, node_name=node_name)
            processed_filters.append(fname)

        for pname in ingress_ref_map.get('ingressPolicy', []):
            qos_com.QosUtils.create_qos_ingress_deployment(name=pname, node_name=node_name)

        # create egress deployments
        for finfo in egress_ref_map.get('filters', []):
            fname = finfo.get('name')
            if fname in processed_filters:
                continue
            FilterUtils.create_filter_deployment(name=fname, ftype=api_filterdepl.ENUM_FILTERDEPLOYMENTSPEC_FILTER_TYPE_FILTER, node_name=node_name)

        for pname in egress_ref_map.get('egressPolicy', []):
            qos_com.QosUtils.create_qos_egress_deployment(name=pname, node_name=node_name)

    @staticmethod
    def build_gateway_map(sub_interfaces, if_obj):
        ipv4_gw_map = {}
        ipv6_gw_map = {}
        all_v4 = []
        all_v6 = []
        if if_obj is not None and isinstance(if_obj, api_routedintf.RoutedInterface):
            ipv4_gateways = []
            ipv6_gateways = []
            if if_obj.spec.ipv4_addresses is not None:
                for addr in if_obj.spec.ipv4_addresses:
                    ipv4_gateways.append({'ipPrefix': addr.ip_prefix.lower(), 'primary': addr.primary if addr.primary is not None else False})
                    all_v4.append(addr.ip_prefix)
            if if_obj.spec.ipv6_addresses is not None:
                for addr in if_obj.spec.ipv6_addresses:
                    ipv6_gateways.append({'ipPrefix': addr.ip_prefix.lower(), 'primary': addr.primary if addr.primary is not None else False})
                    all_v6.append(addr.ip_prefix)

            # get node name
            for subif in sub_interfaces:
                node_name = subif['node']
                ipv4_gw_map[node_name] = ipv4_gateways
                ipv6_gw_map[node_name] = ipv6_gateways
        elif if_obj is not None and isinstance(if_obj, api_irbintf.IRBInterface):
            irb_addr_info = EdaUtils.get_irb_addresses(irb_if_obj=if_obj)
            ipv4_addr_map = irb_addr_info.get(V4_ADDR_MAP)
            ipv6_addr_map = irb_addr_info.get(V6_ADDR_MAP)
            all_v4 = irb_addr_info.get(V4_ADDRS)
            all_v6 = irb_addr_info.get(V6_ADDRS)

            for subif in sub_interfaces:
                node_name = subif['node']
                # get common gateways
                ipv4_gws = [{'ipPrefix': addr.ip_prefix.lower(), 'primary': addr.primary if addr.primary is not None else False} for addr in ipv4_addr_map.get(KEY_ALL_NODES)]
                ipv6_gws = [{'ipPrefix': addr.ip_prefix.lower(), 'primary': addr.primary if addr.primary is not None else False} for addr in ipv6_addr_map.get(KEY_ALL_NODES)]

                # node specific gateways
                for addr in ipv4_addr_map.get(node_name, []):
                    ipv4_gws.append({'ipPrefix': addr.ip_prefix.lower(), 'primary': addr.primary if addr.primary is not None else False})
                for addr in ipv6_addr_map.get(node_name, []):
                    ipv6_gws.append({'ipPrefix': addr.ip_prefix.lower(), 'primary': addr.primary if addr.primary is not None else False})

                ipv4_gw_map[node_name] = ipv4_gws
                ipv6_gw_map[node_name] = ipv6_gws

        return ipv4_gw_map, ipv6_gw_map, all_v4, all_v6

    @staticmethod
    def create_edge_interfaces(sub_interfaces, if_obj, bridge_domain, cr_labels):
        router_name = None

        if if_obj is not None:
            router_name = if_obj.spec.router

        ipv4_gw_map, ipv6_gw_map, _, _ = EdaUtils.build_gateway_map(sub_interfaces=sub_interfaces, if_obj=if_obj)
        # ipv4_gw_map, ipv6_gw_map, all_v4, all_v6 = EdaUtils.build_gateway_map(sub_interfaces=sub_interfaces, if_obj=if_obj)
        eif_created = []
        for subif in sub_interfaces:
            node_name = subif['node']
            vlan_id = subif['vlanID']
            if_res = subif['interfaceResource']
            vlan_strs = [v.strip() for v in vlan_id.split(',')] if ',' in vlan_id else [vlan_id]
            vid = 0
            if vlan_strs[0].isdigit():
                vid = vlan_strs[0]
            elif '-' in vlan_strs[0]:
                vid = vlan_strs[0].split('-')[0]
            encap_type = 'null' if vlan_strs[0] == 'null' else 'dot1q'

            edge_if_name = f"eif-{if_res}-vlan-{vid}"
            if edge_if_name not in eif_created:
                edge_if_spec = {
                    'encapType': encap_type,
                    'vlanID': int(vid),
                    'interfaceResource': if_res
                }

                ipv4_gateways = ipv4_gw_map.get(node_name, [])
                if len(ipv4_gateways) > 0:
                    edge_if_spec['gatewayIPV4Addresses'] = ipv4_gateways

                ipv6_gateways = ipv6_gw_map.get(node_name, [])
                if len(ipv6_gateways) > 0:
                    edge_if_spec['gatewayIPV6Addresses'] = ipv6_gateways

                if router_name is not None:
                    edge_if_spec['router'] = router_name

                if bridge_domain is not None:
                    edge_if_spec['bridgeDomain'] = bridge_domain

                eda.update_cr(
                    schema=s.EDGE_INTERFACE_SCHEMA,
                    name=edge_if_name,
                    spec=edge_if_spec,
                    labels=cr_labels)
                eif_created.append(edge_if_name)

    @staticmethod
    def get_evi(evi: int | None, evi_pool: str | None, alloc_key: str):
        """Get or allocate EVI from spec."""
        if evi is None:
            pool = ecfg.Pool(name=evi_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            evi = pool.alloc(alloc_key)
        return evi

    @staticmethod
    def get_vni(vni: int | None, vni_pool: str | None, alloc_key: str):
        """Get or allocate VNI from spec."""
        if vni is None:
            pool = ecfg.Pool(name=vni_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vni = pool.alloc(alloc_key)
        return vni

    @staticmethod
    def get_tunnel_index(tunnel_index_pool: str, alloc_key: str):
        tunnel_index_pool_obj = ecfg.Pool(name=tunnel_index_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
        return tunnel_index_pool_obj.alloc(alloc_key)

    @staticmethod
    def get_import_export_targets(spec, evi):
        """Derive import and export targets from spec and EVI. Returns (import_target, export_target)."""
        import_target = f'target:{DEFAULT_RD}:{evi}' if spec.import_target is None else spec.import_target
        export_target = f'target:{DEFAULT_RD}:{evi}' if spec.export_target is None else spec.export_target
        return import_target, export_target

    @staticmethod
    def get_bridge_domain_allocations(bd_cr_obj: api_bridgedomain.BridgeDomain):
        alloc_key = EdaUtils.get_bridge_domain_allocation_key(bd=bd_cr_obj)
        if bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNVXLAN:
            evi = EdaUtils.get_evi(evi=bd_cr_obj.spec.evi, evi_pool=bd_cr_obj.spec.evi_pool, alloc_key=alloc_key)
            vni = EdaUtils.get_vni(vni=bd_cr_obj.spec.encap_options.vxlan.vni, vni_pool=bd_cr_obj.spec.encap_options.vxlan.vni_pool, alloc_key=alloc_key)
            import_target, export_target = EdaUtils.get_import_export_targets(spec=bd_cr_obj.spec, evi=evi)
            tunnel_index = EdaUtils.get_tunnel_index(tunnel_index_pool=bd_cr_obj.spec.encap_options.vxlan.tunnel_index_pool, alloc_key=alloc_key)
            return {
                'evi': evi,
                'vni': vni,
                'importTarget': import_target,
                'exportTarget': export_target,
                'tunnelIndex': tunnel_index
            }
        elif bd_cr_obj.spec.type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
            evi = EdaUtils.get_evi(evi=bd_cr_obj.spec.evi, evi_pool=bd_cr_obj.spec.evi_pool, alloc_key=alloc_key)
            import_target, export_target = EdaUtils.get_import_export_targets(spec=bd_cr_obj.spec, evi=evi)
            return {
                'evi': evi,
                'importTarget': import_target,
                'exportTarget': export_target
            }
        return {}

    @staticmethod
    def get_bridge_domain_allocation_key(bd: api_bridgedomain.BridgeDomain):
        name = bd.metadata.name
        return f'bd-{name}'

    @staticmethod
    def get_router_allocation_key(rtr: api_router.Router):
        name = rtr.metadata.name
        return f'rtr-{name}'

    @staticmethod
    def get_router_allocations(rtr_cr_obj: api_router.Router):
        alloc_key = EdaUtils.get_router_allocation_key(rtr=rtr_cr_obj)
        if rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNVXLAN:
            evi = EdaUtils.get_evi(evi=rtr_cr_obj.spec.evi, evi_pool=rtr_cr_obj.spec.evi_pool, alloc_key=alloc_key)
            vni = EdaUtils.get_vni(vni=rtr_cr_obj.spec.encap_options.vxlan.vni, vni_pool=rtr_cr_obj.spec.encap_options.vxlan.vni_pool, alloc_key=alloc_key)
            import_target, export_target = EdaUtils.get_import_export_targets(rtr_cr_obj.spec, evi)
            tunnel_index = EdaUtils.get_tunnel_index(tunnel_index_pool=rtr_cr_obj.spec.encap_options.vxlan.tunnel_index_pool, alloc_key=alloc_key)
            return {
                'evi': evi,
                'vni': vni,
                'importTarget': import_target,
                'exportTarget': export_target,
                'tunnelIndex': tunnel_index
            }
        elif rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_EVPNMPLS or rtr_cr_obj.spec.type == api_router.ENUM_ROUTERSPEC_TYPE_IPVPN:
            evi = EdaUtils.get_evi(evi=rtr_cr_obj.spec.evi, evi_pool=rtr_cr_obj.spec.evi_pool, alloc_key=alloc_key)
            import_target, export_target = EdaUtils.get_import_export_targets(rtr_cr_obj.spec, evi)
            return {
                'evi': evi,
                'importTarget': import_target,
                'exportTarget': export_target
            }
        return {}

    @staticmethod
    def get_primary_IPs(if_obj):
        ips = []
        for addr in if_obj.spec.ipv4_addresses:
            if addr.primary is True:
                ips.append(addr.ip_prefix)
        for addr in if_obj.spec.ipv6_addresses:
            if addr.primary is True:
                ips.append(addr.ip_prefix)
        return ips

    @staticmethod
    def calculate_operational_state(total_num_states: int, num_up_states: int, num_down_states: int, num_unknown_states: int):
        if total_num_states == 0 or num_unknown_states > 0:
            return ENUM_OPER_STATE_UNKNOWN
        if num_up_states == total_num_states:
            return ENUM_OPER_STATE_UP
        if num_down_states == total_num_states:
            return ENUM_OPER_STATE_DOWN
        return ENUM_OPER_STATE_DEGRADED

    @staticmethod
    def get_crd_compliant_subif_oper_state(oper_state: str):
        if oper_state == ENUM_OPER_STATE_UP:
            return api_vlan.ENUM_SUBINTERFACESTATUS_OPERATIONAL_STATE_UP
        elif oper_state == ENUM_OPER_STATE_DOWN:
            return api_vlan.ENUM_SUBINTERFACESTATUS_OPERATIONAL_STATE_DOWN
        elif oper_state == ENUM_OPER_STATE_DEGRADED:
            return api_vlan.ENUM_SUBINTERFACESTATUS_OPERATIONAL_STATE_DEGRADED
        elif oper_state == ENUM_OPER_STATE_UNKNOWN:
            return api_vlan.ENUM_SUBINTERFACESTATUS_OPERATIONAL_STATE_UNKNOWN

    @staticmethod
    def get_uplink_infos(cr_obj: api_bridgeintf.BridgeInterface | api_vlan.VLAN, local_uplinks_node_infos: dict, remote_uplinks_node_infos: dict):
        if cr_obj.spec.uplink.uplink_selectors is not None and len(cr_obj.spec.uplink.uplink_selectors) > 0:
            for tlink_cr in ecfg.list_crs(schema=s.TOPOLOGY_LINK_SCHEMA, filter=[], label_filter=cr_obj.spec.uplink.uplink_selectors):
                tlink_obj = TopoLink.from_input(tlink_cr)
                if len(tlink_obj.spec.links) > 0 and tlink_obj.spec.links[0].type == ENUM_TYPE_INTERSWITCH:
                    # process only matching links with type interswitch
                    log_msg('**found topolink matching uplink selector:', tlink_obj.metadata.name)
                    node_res_seen = {}
                    for link in tlink_obj.spec.links:
                        res_seen = node_res_seen.setdefault(link.local.node, [])
                        # local interface
                        if link.local.interface_resource not in res_seen:
                            if_cr = ecfg.get_cr(schema=api_intfstate.INTERFACESTATE_SCHEMA, name=link.local.interface_resource)
                            if not if_cr:  # pragma: no cover
                                raise e.MissingDependency(type='InterfaceState', name=link.local.interface_resource)
                            for node, if_info in ifutils.get_node_if_info(if_state_cr=if_cr).items():
                                node_intfs = local_uplinks_node_infos.setdefault(node, [])
                                node_intfs.append(if_info)
                            res_seen.append(link.local.interface_resource)

                        res_seen = node_res_seen.setdefault(link.remote.node, [])
                        if link.remote.interface_resource not in res_seen:
                            # remote interface
                            if_cr = ecfg.get_cr(schema=api_intfstate.INTERFACESTATE_SCHEMA, name=link.remote.interface_resource)
                            if not if_cr:  # pragma: no cover
                                raise e.MissingDependency(type='InterfaceState', name=link.remote.interface_resource)
                            for node, if_info in ifutils.get_node_if_info(if_state_cr=if_cr).items():
                                node_intfs = remote_uplinks_node_infos.setdefault(node, [])
                                node_intfs.append(if_info)
                            res_seen.append(link.remote.interface_resource)

            log_msg('**local_uplinks_node_infos:', dict=local_uplinks_node_infos)
            log_msg('**remote_uplinks_node_infos:', dict=remote_uplinks_node_infos)

    @staticmethod
    def get_esi_for_es(es_name: str):
        es_idx_pool = ecfg.Pool(name=ES_INDEX_POOL, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
        es_idx = es_idx_pool.alloc(es_name)
        hex_val = '{:06X}'.format(int(es_idx))
        esi = "00:" + OUI_FOR_ES + ":" + ":".join(hex_val[i:i + 2] for i in range(0, len(hex_val), 2)) + ":00:00:00"
        return esi

    @staticmethod
    def get_system_if_ipv4_address(node_name):
        sys_if_state_crs = ecfg.list_crs(
            schema=api_sysintfstate.SYSTEMINTERFACESTATE_SCHEMA,
            filter=[f'spec.node={node_name}']
        )
        if not sys_if_state_crs:  # pragma: no cover
            raise e.MissingDependency(type='SystemInterfaceState', name=node_name)
        ipv4_address = sys_if_state_crs[0].get(api_sysintfstate.constants.Y_SPEC, {}).get(api_sysintfstate.constants.Y_IPV4ADDRESS)
        if not ipv4_address:  # pragma: no cover
            return None
        return ipv4_address.split('/')[0]

    @staticmethod
    def get_irb_addresses(irb_if_obj: api_irbintf.IRBInterface):
        ipv4_addr_map = {KEY_ALL_NODES: []}
        ipv6_addr_map = {KEY_ALL_NODES: []}
        # primary_addr_map = {KEY_ALL_NODES: []}
        all_v4 = []
        all_v6 = []
        nodes = set()
        if irb_if_obj.spec.ip_addresses:
            for addr in irb_if_obj.spec.ip_addresses:
                key = KEY_ALL_NODES
                if addr.node and addr.node != "":
                    key = addr.node
                    nodes.add(addr.node)
                if addr.ipv4_address:
                    v4addrs = ipv4_addr_map.setdefault(key, [])
                    v4addrs.append(addr.ipv4_address)
                    # if addr.ipv4Address.primary is True:
                    #     p_ips = primary_addr_map.setdefault(key, [])
                    #     p_ips.append(addr.ipv4Address.ipPrefix)
                    all_v4.append(addr.ipv4_address.ip_prefix)
                if addr.ipv6_address:
                    v6addrs = ipv6_addr_map.setdefault(key, [])
                    v6addrs.append(addr.ipv6_address)
                    # if addr.ipv6Address.primary is True:
                    #     p_ips = primary_addr_map.setdefault(key, [])
                    #     p_ips.append(addr.ipv6Address.ipPrefix)
                    all_v6.append(addr.ipv6_address.ip_prefix)

        return {
            V4_ADDR_MAP: ipv4_addr_map,
            V6_ADDR_MAP: ipv6_addr_map,
            V4_ADDRS: all_v4,
            V6_ADDRS: all_v6,
            IRB_NODES: nodes
        }

    @staticmethod
    def get_router_id(rtr_cr_obj: api_router.Router, node_name: str):
        if rtr_cr_obj.spec.router_id is not None and rtr_cr_obj.spec.router_id != "":
            return rtr_cr_obj.spec.router_id
        # return system ip from system interface.
        system_ip = EdaUtils.get_system_if_ipv4_address(node_name=node_name)
        if not system_ip:
            raise e.InvalidInput('No IPv4 address found for system interface, configure IPv4 address for system interface or use routerID in router')
        return system_ip

    @staticmethod
    def get_rd(router_id: str, evi: int):
        return f'{router_id}:{evi}'

    @staticmethod
    def get_interconnect_allocation_key(prefix: str, name: str, namespace: str) -> str:
        return f"{prefix}{KEY_SEPARATOR}{namespace}{KEY_SEPARATOR}{name}"

    @staticmethod
    def get_rd_with_type(router_id: str = None,
                         asn: int = None,
                         rd_type: str = None,
                         assigned_number: str = None,
                         rd_pool: str = None,
                         alloc_key: str = None):
        admin_part = assigned_number if assigned_number is not None and assigned_number != "" else None
        if admin_part is None and (rd_pool is not None and rd_pool != ""):
            # allocate from pool
            rd_pool_obj = ecfg.Pool(name=rd_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            admin_part = rd_pool_obj.alloc(alloc_key)

        if rd_type == 'Type 0' or rd_type == 'Type 2':
            return f'{asn}:{admin_part}'
        else:
            return f'{router_id}:{admin_part}'

    @staticmethod
    def get_router_configured_name(rtr_cr_obj: api_router.Router):
        return rtr_cr_obj.spec.configured_name if rtr_cr_obj.spec.configured_name is not None and rtr_cr_obj.spec.configured_name != "" else rtr_cr_obj.metadata.name

    @staticmethod
    def get_bridge_domain_configured_name(bd_cr_obj: api_bridgedomain.BridgeDomain):
        return bd_cr_obj.spec.configured_name if bd_cr_obj.spec.configured_name is not None and bd_cr_obj.spec.configured_name != "" else bd_cr_obj.metadata.name


class EosUtils:
    @staticmethod
    def get_subif_name(ifname, subif_index):
        return f'{ifname}.{subif_index}'

    @staticmethod
    def add_nw_vxlan_if_config(configs: list, import_target, export_target, vlan_vni: dict, system_ip):
        for vlan, vni in vlan_vni.items():
            evpn_cfg = {
                'name': vlan,
                'config': {
                    'name': vlan,
                    'redistribute': [
                        'LEARNED',
                        'ROUTER_MAC',
                        'HOST_ROUTE'
                    ],
                    'route-distinguisher': f'{system_ip}:{vni}'
                },
                'route-target': {
                    'config': {
                        'export': [
                            export_target
                        ],
                        'import': [
                            import_target
                        ]
                    },
                },
                'vlans': {
                    'vlan': {
                        'vlan-id': vlan,
                        'config': {
                            'vlan-id': vlan
                        }
                    }
                }
            }

            configs.append({
                'path': f'.arista.eos.evpn.evpn-instances.evpn-instance{{.name=={vlan}}}',
                'config': json.dumps(evpn_cfg),
                'operation': 'Create'
            })

            EosUtils.add_default_vxlan_if_cfg(configs=configs)
            EosUtils.add_vlan_vni_cfg(configs=configs, vlan=vlan, vni=vni)

    @staticmethod
    def add_default_vxlan_if_cfg(configs: list):
        vxlan_if_cfg = {
            'name': 'Vxlan1',
            'config': {
                'name': 'Vxlan1',
                'type': "other"
            },
            'arista-vxlan': {
                'config': {
                    'src-ip-intf': 'Loopback0'
                }
            }
        }
        configs.append({
            'path': '.interfaces.interface{.name=="Vxlan1"}',
            'config': json.dumps(vxlan_if_cfg),
            'operation': 'Create'
        })

    @staticmethod
    def add_vlan_vni_cfg(configs: list, vlan, vni):
        vlan_to_vni_cfg = {
            'config': {
                'vlan': vlan,
                'vni': vni
            },
            'vlan': vlan
        }
        configs.append({
            'path': f'.interfaces.interface{{.name=="Vxlan1"}}.arista-vxlan.vlan-to-vnis.vlan-to-vni{{.vlan=={vlan}}}',
            'config': json.dumps(vlan_to_vni_cfg),
            'operation': 'Create'
        })

    @staticmethod
    def add_vrf_vni_cfg(configs: list, vrf, vni):
        vrf_to_vni_cfg = {
            'config': {
                'vrf': vrf,
                'vni': vni
            },
            'vrf': vrf
        }
        configs.append({
            'path': f'.interfaces.interface{{.name=="Vxlan1"}}.arista-vxlan.vrf-to-vnis.vrf-to-vni{{.vrf=="{vrf}"}}',
            'config': json.dumps(vrf_to_vni_cfg),
            'operation': 'Create'
        })

    @staticmethod
    def build_address_config(ip_addresses, isV4=True):
        ip_addresses_conf = []
        if ip_addresses is not None and len(ip_addresses) > 0:
            for address in ip_addresses:
                norm_pfx = normalize_ipv6_ip_prefix_for_device_config(address.ip_prefix) if isV4 is False else address.ip_prefix
                parts = norm_pfx.split('/')
                add_cfg = {
                    'config': {
                        'ip': parts[0],
                        'prefix-length': parts[1]
                    },
                    'ip': parts[0]
                }
                if isV4 is True and (address.primary is None or address.primary is False):
                    add_cfg['config']['type'] = 'SECONDARY'
                ip_addresses_conf.append(add_cfg)
        return ip_addresses_conf

    def add_subif_ipv4_config(ip_addresses, subif_cfg):
        ip_addresses_conf = EosUtils.build_address_config(ip_addresses=ip_addresses)
        if len(ip_addresses_conf) == 0:
            return
        subif_cfg.setdefault('ipv4', {
            'addresses': {
                'address': ip_addresses_conf
            },
            'config': {
                'enabled': True
            }
        })

    def add_subif_ipv6_config(ip_addresses, subif_cfg):
        ip_addresses_conf = EosUtils.build_address_config(ip_addresses=ip_addresses, isV4=False)
        if len(ip_addresses_conf) == 0:
            return
        subif_cfg.setdefault('ipv6', {
            'addresses': {
                'address': ip_addresses_conf
            },
            'config': {
                'enabled': True
            }
        })

    @staticmethod
    def get_router_intf_attachment_config(id, intf_name, router_name, operation, vlan_id=None):
        # router attachment.

        cfg = {
            'id': id,
            'interface': intf_name,
        }

        if vlan_id is not None:
            cfg['subinterface'] = vlan_id

        rtr_if_cfg = {
            'interfaces': {
                'interface': [
                    {
                        'id': id,
                        'config': cfg
                    }
                ]
            }
        }

        return {"path": f'.network-instances.network-instance{{.name=="{router_name}"}}',
                "config": json.dumps(rtr_if_cfg),
                "operation": operation}


class NxosUtils:
    @staticmethod
    def get_subif_name(ifname, subif_index):
        return f'{ifname}.{subif_index}'

    @staticmethod
    def add_nw_vxlan_if_config(configs: list, import_target, export_target, vlan_vni: dict, system_ip):
        """
        router bgp 104
            evpn
            vni 200 l2
                rd 11.0.0.5:200
                route-target import 1:100
                route-target export 1:100
        """
        for vlan, vni in vlan_vni.items():
            vni_key = f'vxlan-{vni}'
            evpn_cfg = {
                'encap': vni_key,
                'rd': f'rd:ipv4-nn2:{system_ip}:{vni}',
                'rttp-items': {
                    'RttP-list': [
                        {
                            'ent-items': {
                                'RttEntry-list': [
                                    {
                                        'rtt': import_target
                                    }
                                ]
                            },
                            'type': 'import'
                        },
                        {
                            'ent-items': {
                                'RttEntry-list': [
                                    {
                                        'rtt': export_target
                                    }
                                ]
                            },
                            'type': 'export'
                        }
                    ]
                }
            }

            configs.append({
                'path': f'.System.evpn-items.bdevi-items.BDEvi-list{{.encap=="{vni_key}"}}',
                'config': json.dumps(evpn_cfg),
                'operation': 'Create'
            })

            NxosUtils.add_default_vxlan_if_cfg(configs=configs)
            NxosUtils.add_vlan_vni_cfg(configs=configs, vlan=vlan, vni=vni)

    @staticmethod
    def add_default_vxlan_if_cfg(configs: list):
        """
        interface nve1
            no shutdown
            host-reachability protocol bgp
            advertise virtual-rmac
            source-interface loopback0
        """
        vxlan_if_cfg = {
            'epId': 1,
            'adminSt': 'enabled',
            'sourceInterface': 'lo0',
            'hostReach': 'bgp',
            'advertiseVmac': True
        }
        configs.append({
            'path': '.System.eps-items.epId-items.Ep-list{.epId==1}',
            'config': json.dumps(vxlan_if_cfg),
            'operation': 'Create'
        })

    @staticmethod
    def add_vlan_vni_cfg(configs: list, vlan, vni):
        """
        interface nve1
            member vni 200
                ingress-replication protocol bgp
        """
        vni_cfg = {
            'IngRepl-items': {
                'proto': 'bgp'
            },
            'vni': vni
        }

        configs.append({
            'path': f'.System.eps-items.epId-items.Ep-list{{.epId==1}}.nws-items.vni-items.Nw-list{{.vni=={vni}}}',
            'config': json.dumps(vni_cfg),
            'operation': 'Create'
        })

        """
        vlan 201
            vn-segment 200
        """
        vlan_cfg = {
            'accEncap': f'vxlan-{vni}'
        }

        configs.append({
            "path": f'.System.bd-items.bd-items.BD-list{{.fabEncap=="vlan-{vlan}"}}',
            "config": json.dumps(vlan_cfg),
            "operation": "Update"
        })

    @staticmethod
    def add_vrf_vni_cfg(configs: list, vrf, vni):
        """
        interface nve1
            member vni 200 associate-vrf
        """
        vni_cfg = {
            'vni': vni,
            'associateVrfFlag': True
        }

        configs.append({
            'path': f'.System.eps-items.epId-items.Ep-list{{.epId==1}}.nws-items.vni-items.Nw-list{{.vni=={vni}}}',
            'config': json.dumps(vni_cfg),
            'operation': 'Create'
        })

    @staticmethod
    def build_address_config(ip_addresses, tag, isV4=True):
        ip_addresses_conf = []
        networks = []
        if ip_addresses is not None and len(ip_addresses) > 0:
            for address in ip_addresses:
                pfx_for_cfg = normalize_ipv6_ip_prefix_for_device_config(address.ip_prefix) if isV4 is False else address.ip_prefix
                add_cfg = {
                    'addr': pfx_for_cfg,
                    'type': 'primary'
                }
                networks.append({
                    'addr': iputils.get_network_for_address(pfx_for_cfg)
                })
                if isV4 is True and (address.primary is None or address.primary is False):
                    add_cfg['type'] = 'secondary'
                ip_addresses_conf.append(add_cfg)
        return ip_addresses_conf, networks

    @staticmethod
    def get_router_intf_attachment_config(ref_path, router_name):
        """
        interface Vlan2
            vrf member rtr1
        """
        # router attachment.
        cfg = {
            'RsVrfMbr-list': [
                {
                    "tDn": ref_path
                }
            ]
        }

        return {"path": f'.System.inst-items.Inst-list{{.name=="{router_name}"}}.rsvrfMbr-items',
                "config": json.dumps(cfg),
                "operation": 'Update'}


class AlarmUtils:
    @staticmethod
    def get_vxlan_intf_down_alarm_name(cr_name: str, node_name: str):
        return f'{VXLAN_INTF_DOWN}-{cr_name}-node-{node_name}'

    @staticmethod
    def get_routed_interface_down_alarm_name(cr_name: str):
        return f'{ROUTED_INTF_DOWN}-{cr_name}'

    @staticmethod
    def get_routed_interface_degraded_alarm_name(cr_name: str):
        return f'{ROUTED_INTF_DEGRADED}-{cr_name}'

    @staticmethod
    def get_irb_interface_down_alarm_name(cr_name: str):
        return f'{IRB_INTF_DOWN}-{cr_name}'

    @staticmethod
    def get_irb_interface_degraded_alarm_name(cr_name: str):
        return f'{IRB_INTF_DEGRADED}-{cr_name}'

    @staticmethod
    def get_bridge_domain_member_down_alarms(bridge_domain: str, node: str) -> str:
        bd_member_path = f'.apps.bridgedomain{{.name=="{bridge_domain}"}}.memberalarm{{.nodename=="{node}"}}'
        fields = ['alarmName']
        bridge_domain_member_state = get_state_params(bd_member_path, fields, False)
        if bridge_domain_member_state is not None:
            return bridge_domain_member_state.get('alarmName')

    @staticmethod
    def raise_vxlan_intf_down_alarm(schema, cr_name: str, node_name: str,
                                    vxlan_intf_down_reason: str, jspath: str, parent_alarms: list[str]):
        probable_cause = 'VXLAN interface is operationally down'
        if vxlan_intf_down_reason:
            probable_cause += f': {vxlan_intf_down_reason}'
        afunc.raise_vxlan_interface_down_alarm(
            name=AlarmUtils.get_vxlan_intf_down_alarm_name(cr_name=cr_name, node_name=node_name),
            resource=cr_name,
            kind=schema.kind,
            probable_cause=probable_cause,
            remedial_action='Verify the operational state of the VXLAN interface.',
            jspath=jspath,
            parent_alarm=parent_alarms,
            targets_affected=[{"name": node_name}],
        )

    @staticmethod
    def raise_subinterfacedown_alarm(schema, resource_name: str, alarm_name: str,
                                     node_name: str, jspath: str, oper_down_reason: str,
                                     parent_alarms: list[str]):
        afunc.raise_subinterface_down_alarm(
            name=alarm_name,
            resource=resource_name,
            kind=schema.kind,
            probable_cause=f'The subinterface is operationally down: {oper_down_reason}',
            remedial_action='Verify the operational state and health of the subinterface.',
            jspath=jspath,
            parent_alarm=parent_alarms,
            targets_affected=[{"name": node_name}]
        )

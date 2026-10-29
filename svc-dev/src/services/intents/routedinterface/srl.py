#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
import utils.schema as s
import json
import utils.interface as intfutils
from services.intents.common.utils import (
    SrlUtils,
    SUBIF_IDX_POOL_ANNOTATION,
    SRL_LEARNUNSOLICITED,
    SUBIF_DEFAULT,
    SUBIF_ANY,
    SUBIF_UNTAGGED,
)
from common.constants import SUBIF_POOL, PLATFORM_SRL, SCOPE_GLOBAL, TAG_PLATFORM
from utils.log import log_msg
from services.intents.common.imports import (
    routedinterface as api_routedintf,
    vlanstate as api_vlanstate,
    servicescommon as api_servicescom,
    Y_METADATA,
    Y_NAME,
    Y_SPEC,
)


class SrlBase:
    def handle_cr(self, cr_obj: api_routedintf.RoutedInterface, configured_rtr_name, node_cr, if_info, ingress_ref_map, egress_ref_map):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []
        norm_intf_name = if_info.get('interface')
        node_intf_name = if_info.get('nodeInterface')
        intf_res = if_info.get('interfaceResource')
        isLoopback = if_info.get('isLoopback')

        n_intf_tuple = intfutils.get_node_interface_info(norm_intf_name=norm_intf_name, node_cr=node_cr, isLoopback=isLoopback)

        vlan_id, subif_index = self._add_sub_if_config(cr_obj=cr_obj,
                                                       node_name=node_name,
                                                       node_platform=node_platform,
                                                       intf_name=n_intf_tuple[0],
                                                       intf_path=n_intf_tuple[1],
                                                       configs=configs,
                                                       ingress_ref_map=ingress_ref_map,
                                                       egress_ref_map=egress_ref_map,
                                                       norm_intf_name=norm_intf_name,
                                                       isLoopback=isLoopback)

        sub_intf_name = SrlUtils.get_subif_name(ifname=n_intf_tuple[0], subif_index=subif_index)

        self._add_bfd_config(cr_obj=cr_obj,
                             sub_intf_name=sub_intf_name,
                             configs=configs)

        self._add_nw_inst_config(cr_obj=cr_obj,
                                 sub_intf_name=sub_intf_name,
                                 configured_rtr_name=configured_rtr_name,
                                 configs=configs)

        # create node config cr
        eda.update_cr(schema=s.CONFIG_SCHEMA,
                      name=f'rtrif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})
        rtr_if_info = {
            api_vlanstate.constants.Y_INTERFACE: norm_intf_name,
            api_vlanstate.constants.Y_NODEINTERFACE: node_intf_name,
            api_vlanstate.constants.Y_NODESUBINTERFACE: sub_intf_name,
            api_vlanstate.constants.Y_NODE: node_name,
            api_vlanstate.constants.Y_OPERATINGSYSTEM: PLATFORM_SRL,
            api_vlanstate.constants.Y_SUBINTERFACEINDEX: subif_index,
            api_vlanstate.constants.Y_INTERFACERESOURCE: intf_res
        }
        if isLoopback is False:
            rtr_if_info[api_vlanstate.constants.Y_VLANID] = vlan_id

        return rtr_if_info

    def _add_sub_if_config(self, cr_obj: api_routedintf.RoutedInterface, node_name, node_platform, intf_name,
                           intf_path, configs, ingress_ref_map,
                           egress_ref_map, norm_intf_name, isLoopback=False):
        desc = cr_obj.spec.description if cr_obj.spec.description is not None else cr_obj.metadata.name
        subif_cfg = {
            'admin-state': 'enable',
            'description': desc,
        }

        if isLoopback is False:
            subif_cfg['ip-mtu'] = cr_obj.spec.ip_mtu
            subif_cfg['type'] = 'routed'
            subif_cfg['vlan'] = {}

        vlan_id, subif_index = self._add_vlan_config(cr_obj=cr_obj, node_name=node_name, subif_cfg=subif_cfg, norm_intf_name=norm_intf_name, isLoopback=isLoopback)
        self._add_subif_ipv4_config(cr_obj=cr_obj, subif_cfg=subif_cfg)
        self._add_subif_ipv6_config(cr_obj=cr_obj, subif_cfg=subif_cfg)
        self.add_ingress_egress_config(ingress_ref_map=ingress_ref_map,
                                       egress_ref_map=egress_ref_map,
                                       node_if_name=intf_name,
                                       node_platform=node_platform,
                                       subif_index=subif_index,
                                       configs=configs)
        configs.append({
            "path": f'{intf_path}.subinterface{{.index=={subif_index}}}',
            "config": json.dumps(subif_cfg),
            "operation": "Create"
        })
        return vlan_id, subif_index

    def _add_bfd_config(self, cr_obj: api_routedintf.RoutedInterface, sub_intf_name, configs):
        if cr_obj.spec.bfd is not None and cr_obj.spec.bfd.enabled is True:
            SrlUtils.add_intf_bfd_cfg(ifname=sub_intf_name, bfd_obj=cr_obj.spec.bfd, configs=configs)

    def _add_nw_inst_config(self, cr_obj: api_routedintf.RoutedInterface, sub_intf_name, configured_rtr_name, configs):
        configs.append(SrlUtils.get_router_intf_attachment_config(intf_name=sub_intf_name, router_name=configured_rtr_name, operation="Update"))

    def _add_vlan_config(self, cr_obj: api_routedintf.RoutedInterface, node_name, subif_cfg, norm_intf_name, isLoopback=False):
        if isLoopback is True:
            subif_pool_obj = ecfg.Pool(
                name=SUBIF_POOL, scope=f'{node_name}-{norm_intf_name}', type=ecfg.Pool.TYPE_INDEX)
            subif_index = subif_pool_obj.alloc(f'rif-{cr_obj.metadata.name}')
            log_msg(f'Got SUBIF index allocation for {node_name}-{norm_intf_name}: {subif_index}')
            return "", subif_index

        vlan_id = cr_obj.spec.vlan_id
        if vlan_id == 'pool':
            vlan_pool_obj = ecfg.Pool(name=cr_obj.spec.vlan_pool, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            vlan_id = str(vlan_pool_obj.alloc(f'rif-{cr_obj.metadata.name}'))
            log_msg(f'Got VLAN allocation for {node_name}-{norm_intf_name}: {vlan_id}')

        sub_if_id = SUBIF_DEFAULT
        encap_cfg = {}
        vlan_strs = [v.strip() for v in vlan_id.split(',')] if ',' in vlan_id else [vlan_id]
        for vid in vlan_strs:
            if vid.isdigit():
                encap_cfg['single-tagged'] = {'vlan-id': vid}
                sub_if_id = int(vid)
            elif vid == 'any':
                encap_cfg['single-tagged'] = {'vlan-id': 'optional'}
                sub_if_id = SUBIF_ANY
            elif vid == 'untagged':
                encap_cfg['untagged'] = {}
                sub_if_id = SUBIF_UNTAGGED
            elif '-' in vid:
                v_range = vid.split('-')
                single_tagged_range = encap_cfg.setdefault('single-tagged-range', {})
                ranges = single_tagged_range.setdefault('low-vlan-id', [])
                ranges.append({'range-low-vlan-id': v_range[0], 'high-vlan-id': v_range[1]})
                sub_if_id = int(v_range[0])
        if isLoopback is False:
            subif_cfg['vlan']['encap'] = encap_cfg

        interface_index_pool_name = None
        if cr_obj.metadata.annotations:
            interface_index_pool_name = cr_obj.metadata.annotations.get(SUBIF_IDX_POOL_ANNOTATION, None)

        if interface_index_pool_name:
            migr_sub_if_index = SrlUtils.get_subif_index(pool_name=interface_index_pool_name,
                                                         intf_res_name=cr_obj.spec.interface,
                                                         key=f'rif-{cr_obj.metadata.name}')
            if migr_sub_if_index is not None:
                sub_if_id = migr_sub_if_index

        return vlan_id, sub_if_id

    def _add_subif_ipv4_config(self, cr_obj: api_routedintf.RoutedInterface, subif_cfg):
        ip_addresses_conf = SrlUtils.build_address_config(ip_addresses=cr_obj.spec.ipv4_addresses, anycast=False)
        if len(ip_addresses_conf) == 0:
            return
        ip_conf = subif_cfg.setdefault('ipv4', {
            'admin-state': 'enable',
            'address': ip_addresses_conf,
        })

        self._add_proxyArp_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_learnUnsolicited_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_arpTimeout_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_hostRoutePopulate_cfg(cr_obj=cr_obj, ip_cfg=ip_conf, tag='arp')
        SrlUtils.add_ipv4_params_config(v4_params=cr_obj.spec.ipv4, config=ip_conf)

    def _add_proxyArp_cfg(self, cr_obj: api_routedintf.RoutedInterface, ip_cfg):
        if cr_obj.spec.l3_proxy_arpnd is not None and cr_obj.spec.l3_proxy_arpnd.proxy_arp is True:
            arp_cfg = ip_cfg.setdefault('arp', {})
            arp_cfg['proxy-arp'] = True

    def _add_learnUnsolicited_cfg(self, cr_obj: api_routedintf.RoutedInterface, ip_cfg):
        if cr_obj.spec.ipv4 and cr_obj.spec.ipv4.learn_unsolicited_arp and cr_obj.spec.ipv4.learn_unsolicited_arp == api_servicescom.ENUM_IPV4PARAMETERS_LEARN_UNSOLICITED_ARP_ENABLED:
            arp_cfg = ip_cfg.setdefault('arp', {})
            arp_cfg['learn-unsolicited'] = True

    def _add_arpTimeout_cfg(self, cr_obj: api_routedintf.RoutedInterface, ip_cfg):
        if cr_obj.spec.ipv4 and cr_obj.spec.ipv4.arp_timeout_seconds:
            arp_cfg = ip_cfg.setdefault('arp', {})
            arp_cfg['timeout'] = cr_obj.spec.ipv4.arp_timeout_seconds

    def _add_subif_ipv6_config(self, cr_obj: api_routedintf.RoutedInterface, subif_cfg):
        ip_addresses_conf = SrlUtils.build_address_config(ip_addresses=cr_obj.spec.ipv6_addresses, anycast=False)
        ip_conf = {}
        if len(ip_addresses_conf) > 0:
            ip_conf['address'] = ip_addresses_conf
            self._add_proxyNd_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
            self._add_learnUnsolicited_cfg_v6(cr_obj=cr_obj, ip_cfg=ip_conf)
            self._add_hostRoutePopulate_cfg(cr_obj=cr_obj, ip_cfg=ip_conf, tag='neighbor-discovery')

        rtr_adv_cfg = SrlUtils.build_ipv6_router_adv_config(v6_params=cr_obj.spec.ipv6)
        if len(rtr_adv_cfg) > 0:
            ip_conf['router-advertisement'] = rtr_adv_cfg

        if len(ip_conf) > 0:
            ip_conf['admin-state'] = 'enable'
            subif_cfg.setdefault('ipv6', ip_conf)

    def _add_proxyNd_cfg(self, cr_obj: api_routedintf.RoutedInterface, ip_cfg):
        if cr_obj.spec.l3_proxy_arpnd is not None and cr_obj.spec.l3_proxy_arpnd.proxy_nd is True:
            arp_cfg = ip_cfg.setdefault('neighbor-discovery', {})
            arp_cfg['proxy-nd'] = True

    def _add_learnUnsolicited_cfg_v6(self, cr_obj: api_routedintf.RoutedInterface, ip_cfg):
        if cr_obj.spec.ipv6 and cr_obj.spec.ipv6.learn_unsolicited_na and cr_obj.spec.ipv6.learn_unsolicited_na != api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_DISABLED:
            nd_cfg = ip_cfg.setdefault('neighbor-discovery', {})
            nd_cfg['learn-unsolicited'] = SRL_LEARNUNSOLICITED[cr_obj.spec.ipv6.learn_unsolicited_na]

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, node_if_name, node_platform, subif_index, configs):
        pass

    def _add_hostRoutePopulate_cfg(self, cr_obj: api_routedintf.RoutedInterface, ip_cfg, tag):
        SrlUtils.add_host_route_populate_cfg(cr_obj.spec.host_route_populate, ip_cfg, tag)


class Srl24XXConfigHandler(SrlBase):
    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, node_if_name, node_platform, subif_index, configs):
        SrlUtils.add_ingress_egress_config_24xx(configs=configs,
                                                node_if_name=node_if_name,
                                                subif_index=subif_index,
                                                node_platform=node_platform,
                                                ingress_ref_map=ingress_ref_map,
                                                egress_ref_map=egress_ref_map)

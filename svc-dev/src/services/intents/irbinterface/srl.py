#!/usr/bin/env python3
import eda_config as ecfg
import eda_common as eda
import utils.ip as iputils
from utils.schema import CONFIG_SCHEMA
import utils.exceptions as e
import json
from common.constants import SCOPE_GLOBAL, IRB_SUBIF_POOL, IRB_NAME, PLATFORM_SRL, TAG_PLATFORM
from services.intents.common.utils import SrlUtils, SRL_LEARNUNSOLICITED, normalize_ipv6_ip_prefix_for_device_config
from utils.log import log_msg
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    vlanstate as api_vlanstate,
    bridgeinterfacestate as api_bridgeintfstate,
    servicescommon as api_servicescom,
    Y_METADATA,
    Y_NAME,
    Y_SPEC,
)


class SrlBase:
    def handle_cr(self, cr_obj: api_irbintf.IRBInterface, node_cr, ingress_ref_map, egress_ref_map, v4_addrs, v6_addrs,
                  bd_configured_name, rtr_configured_name, bd_type):
        node_name = node_cr[Y_METADATA][Y_NAME]
        node_platform = node_cr[Y_SPEC].get(TAG_PLATFORM)
        configs = []

        irb_ifname = IRB_NAME
        subif_index, irb_subif_name = self._get_subintf_info(
            cr_obj=cr_obj, node_name=node_name, interface_name=irb_ifname)

        self._add_irb_config(cr_obj=cr_obj,
                             subif_index=subif_index,
                             irb_subif_name=irb_subif_name,
                             interface_name=irb_ifname,
                             node_name=node_name,
                             node_platform=node_platform,
                             configs=configs,
                             ingress_ref_map=ingress_ref_map,
                             egress_ref_map=egress_ref_map,
                             v4_addrs=v4_addrs,
                             v6_addrs=v6_addrs,
                             bd_configured_name=bd_configured_name,
                             rtr_configured_name=rtr_configured_name)

        self._add_bfd_config(cr_obj=cr_obj,
                             sub_intf_name=irb_subif_name,
                             configs=configs)

        # create node config cr
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'irbif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

        node_irb_info = {
            api_irbintf.constants.Y_NODE: node_name,
            api_irbintf.constants.Y_NODEINTERFACE: irb_subif_name,
            api_irbintf.constants.Y_OPERATINGSYSTEM: PLATFORM_SRL
        }
        if len(v4_addrs) > 0:
            node_irb_info[api_irbintf.constants.Y_IPV4ADDRESSES] = [{
                api_irbintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(),
                api_irbintf.constants.Y_PRIMARY: addr.primary if addr.primary is not None else False,
                api_irbintf.constants.Y_ANYCAST: addr.anycast if hasattr(addr, 'anycast') and addr.anycast is not None else True
            } for addr in v4_addrs]
        if len(v6_addrs) > 0:
            node_irb_info[api_irbintf.constants.Y_IPV6ADDRESSES] = [{
                api_irbintf.constants.Y_IPPREFIX: addr.ip_prefix.lower(),
                api_irbintf.constants.Y_PRIMARY: addr.primary if addr.primary is not None else False,
                api_irbintf.constants.Y_ANYCAST: addr.anycast if hasattr(addr, 'anycast') and addr.anycast is not None else True
            } for addr in v6_addrs]
        return node_irb_info

    def _get_subintf_info(self, cr_obj: api_irbintf.IRBInterface, node_name: str, interface_name: str) -> tuple[int, str]:
        """Resolve IRB subinterface index and full subinterface name from spec.indexAllocation (default: GlobalPool).

        interface_name is the parent IRB interface (e.g. irb0); used for PerNodePool scope and subif naming.
        """
        ia = cr_obj.spec.index_allocation
        mode = api_irbintf.ENUM_INDEXALLOCATION_MODE_GLOBALPOOL
        if ia is not None and ia.mode:
            mode = ia.mode
        bd_key = f'bd-{cr_obj.spec.bridge_domain}'

        if mode == api_irbintf.ENUM_INDEXALLOCATION_MODE_MANUAL:
            if ia is None or ia.index is None:
                raise e.InvalidInput(
                    'indexAllocation.index is required when indexAllocation.mode is Manual'
                )
            subif_index = ia.index
            log_msg(
                f'IRB SubIf index (Manual) for {cr_obj.spec.bridge_domain} on {node_name} '
                f'({interface_name}): {subif_index}'
            )
        elif mode == api_irbintf.ENUM_INDEXALLOCATION_MODE_PERNODEPOOL:
            pool_name = IRB_SUBIF_POOL
            if ia is not None and ia.index_pool:
                pool_name = ia.index_pool
            scope = f'{node_name}-{interface_name}'
            subif_pool = ecfg.Pool(name=pool_name, scope=scope, type=ecfg.Pool.TYPE_INDEX)
            subif_index = subif_pool.alloc(bd_key)
            log_msg(
                f'IRB SubIf index (PerNodePool pool={pool_name} scope={scope}) '
                f'for {cr_obj.spec.bridge_domain}: {subif_index}'
            )
        else:
            subif_pool = ecfg.Pool(name=IRB_SUBIF_POOL, scope=SCOPE_GLOBAL, type=ecfg.Pool.TYPE_INDEX)
            subif_index = subif_pool.alloc(bd_key)
            log_msg(
                f'IRB SubIf index (GlobalPool) for {cr_obj.spec.bridge_domain}: {subif_index}'
            )

        irb_subif_name = SrlUtils.get_subif_name(ifname=interface_name, subif_index=subif_index)
        return subif_index, irb_subif_name

    def _add_irb_config(self, cr_obj: api_irbintf.IRBInterface, subif_index, irb_subif_name, interface_name, node_name, node_platform, configs,
                        ingress_ref_map, egress_ref_map, v4_addrs, v6_addrs, bd_configured_name, rtr_configured_name):
        irb_cfg = {}
        desc = cr_obj.spec.description if cr_obj.spec.description is not None else cr_obj.metadata.name
        anycast_supported_platform = SrlUtils.supports_anycast_gw(node_platform)
        if not anycast_supported_platform:
            for addr in (v4_addrs or []) + (v6_addrs or []):
                if addr.anycast is not None and addr.anycast is True:
                    raise e.InvalidInput(
                        f'anycast-gw is not supported on platform {node_platform!r}; '
                        f'remove anycast: true from address {addr.ip_prefix!r}'
                    )

        subif_cfg = {
            'index': subif_index,
            'description': desc,
            'ip-mtu': cr_obj.spec.ip_mtu,
        }

        if anycast_supported_platform:
            subif_cfg['anycast-gw'] = {'virtual-router-id': 1}
            if cr_obj.spec.anycast_gateway_mac:
                subif_cfg['anycast-gw']['anycast-gw-mac'] = cr_obj.spec.anycast_gateway_mac.upper()

        self._add_subif_ipv4_config(cr_obj=cr_obj, addresses=v4_addrs, subif_cfg=subif_cfg,
                                    anycast_supported_platform=anycast_supported_platform)
        self._add_subif_ipv6_config(cr_obj=cr_obj, addresses=v6_addrs, subif_cfg=subif_cfg,
                                    anycast_supported_platform=anycast_supported_platform)
        self._add_virtualIPDiscovery_cfg(cr_obj=cr_obj, subif_cfg=subif_cfg, node_name=node_name)
        self.add_ingress_egress_config(ingress_ref_map=ingress_ref_map,
                                       egress_ref_map=egress_ref_map,
                                       node_if_name=interface_name,
                                       node_platform=node_platform,
                                       subif_index=subif_index,
                                       configs=configs)

        irb_cfg['subinterface'] = [subif_cfg]
        log_msg(f'irb_cfg:  \n{json.dumps(irb_cfg)}')
        configs.append({"path": f'.interface{{.name=="{interface_name}"}}',
                        "config": json.dumps(irb_cfg),
                        "operation": "Create"})
        # router attachment.
        configs.append(SrlUtils.get_router_intf_attachment_config(intf_name=irb_subif_name, router_name=rtr_configured_name, operation="Update"))
        configs.append(SrlUtils.get_router_intf_attachment_config(intf_name=irb_subif_name, router_name=bd_configured_name, operation="Update"))

    def _add_bfd_config(self, cr_obj: api_irbintf.IRBInterface, sub_intf_name, configs):
        if cr_obj.spec.bfd is not None and cr_obj.spec.bfd.enabled is True:
            SrlUtils.add_intf_bfd_cfg(ifname=sub_intf_name, bfd_obj=cr_obj.spec.bfd, configs=configs)

    def _add_subif_ipv4_config(self, cr_obj: api_irbintf.IRBInterface, addresses, subif_cfg, anycast_supported_platform=True):
        ip_addresses_conf = SrlUtils.build_address_config(ip_addresses=addresses, anycast=True,
                                                          anycast_supported_platform=anycast_supported_platform)
        if len(ip_addresses_conf) == 0:
            return
        ip_conf = subif_cfg.setdefault('ipv4', {
            'admin-state': 'enable',
            'address': ip_addresses_conf,
        })
        self._add_evpnRouteAdvertisementType_arp_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_proxyArp_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_arpTimeout_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_learnUnsolicited_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
        self._add_hostRoutePopulate_cfg(cr_obj=cr_obj, ip_cfg=ip_conf, tag='arp')
        SrlUtils.add_ipv4_params_config(v4_params=cr_obj.spec.ipv4, config=ip_conf)

    def _add_subif_ipv6_config(self, cr_obj: api_irbintf.IRBInterface, addresses, subif_cfg, anycast_supported_platform=True):
        ip_addresses_conf = SrlUtils.build_address_config(ip_addresses=addresses, anycast=True,
                                                          anycast_supported_platform=anycast_supported_platform)
        ip_conf = {}
        if len(ip_addresses_conf) > 0:
            ip_conf['address'] = ip_addresses_conf
            self._add_evpnRouteAdvertisementType_nd_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
            self._add_proxyNd_cfg(cr_obj=cr_obj, ip_cfg=ip_conf)
            self._add_learnUnsolicited_cfg_v6(cr_obj=cr_obj, ip_cfg=ip_conf)
            self._add_hostRoutePopulate_cfg(cr_obj=cr_obj, ip_cfg=ip_conf, tag='neighbor-discovery')

        rtr_adv_cfg = SrlUtils.build_ipv6_router_adv_config(cr_obj.spec.ipv6)
        if len(rtr_adv_cfg) > 0:
            ip_conf['router-advertisement'] = rtr_adv_cfg

        if len(ip_conf) > 0:
            ip_conf['admin-state'] = 'enable'
            subif_cfg.setdefault('ipv6', ip_conf)

    def _add_evpnRouteAdvertisementType_arp_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.evpn_route_advertisement_type is not None and cr_obj.spec.evpn_route_advertisement_type.arp_static is True:
            arp_cfg = ip_cfg.setdefault('arp', {})
            evpn_cfg = arp_cfg.setdefault('evpn', {})
            evpn_adv_cfg = evpn_cfg.setdefault('advertise', [])
            rtr_adv_cfg = {'route-type': 'static'}
            if cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
            evpn_adv_cfg.append(rtr_adv_cfg)
        if cr_obj.spec.evpn_route_advertisement_type is not None and cr_obj.spec.evpn_route_advertisement_type.arp_dynamic is True:
            arp_cfg = ip_cfg.setdefault('arp', {})
            evpn_cfg = arp_cfg.setdefault('evpn', {})
            evpn_adv_cfg = evpn_cfg.setdefault('advertise', [])
            rtr_adv_cfg = {'route-type': 'dynamic'}
            if cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
            evpn_adv_cfg.append(rtr_adv_cfg)

    def _add_proxyArp_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.l3_proxy_arpnd is not None and cr_obj.spec.l3_proxy_arpnd.proxy_arp is True:
            arp_cfg = ip_cfg.setdefault('arp', {})
            arp_cfg['proxy-arp'] = True

    def _add_learnUnsolicited_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.ipv4 and cr_obj.spec.ipv4.learn_unsolicited_arp and cr_obj.spec.ipv4.learn_unsolicited_arp == api_servicescom.ENUM_IPV4PARAMETERS_LEARN_UNSOLICITED_ARP_ENABLED:
            arp_cfg = ip_cfg.setdefault('arp', {})
            arp_cfg['learn-unsolicited'] = True

    def _add_learnUnsolicited_cfg_v6(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.ipv6 and cr_obj.spec.ipv6.learn_unsolicited_na and cr_obj.spec.ipv6.learn_unsolicited_na != api_servicescom.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_DISABLED:
            nd_cfg = ip_cfg.setdefault('neighbor-discovery', {})
            nd_cfg['learn-unsolicited'] = SRL_LEARNUNSOLICITED[cr_obj.spec.ipv6.learn_unsolicited_na]

    def _add_arpTimeout_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.ipv4 and cr_obj.spec.ipv4.arp_timeout_seconds:
            arp_cfg = ip_cfg.setdefault('arp', {})
            arp_cfg['timeout'] = cr_obj.spec.ipv4.arp_timeout_seconds

    def _add_hostRoutePopulate_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg, tag):
        SrlUtils.add_host_route_populate_cfg(cr_obj.spec.host_route_populate, ip_cfg, tag)

    def _add_proxyNd_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.l3_proxy_arpnd is not None and cr_obj.spec.l3_proxy_arpnd.proxy_nd is True:
            arp_cfg = ip_cfg.setdefault('neighbor-discovery', {})
            arp_cfg['proxy-nd'] = True

    def _add_evpnRouteAdvertisementType_nd_cfg(self, cr_obj: api_irbintf.IRBInterface, ip_cfg):
        if cr_obj.spec.evpn_route_advertisement_type is not None and cr_obj.spec.evpn_route_advertisement_type.nd_static is True:
            nd_cfg = ip_cfg.setdefault('neighbor-discovery', {})
            evpn_cfg = nd_cfg.setdefault('evpn', {})
            evpn_adv_cfg = evpn_cfg.setdefault('advertise', [])
            rtr_adv_cfg = {'route-type': 'static'}
            if cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
            evpn_adv_cfg.append(rtr_adv_cfg)

        if cr_obj.spec.evpn_route_advertisement_type is not None and cr_obj.spec.evpn_route_advertisement_type.nd_dynamic is True:
            nd_cfg = ip_cfg.setdefault('neighbor-discovery', {})
            evpn_cfg = nd_cfg.setdefault('evpn', {})
            evpn_adv_cfg = evpn_cfg.setdefault('advertise', [])
            rtr_adv_cfg = {'route-type': 'dynamic'}
            if cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and cr_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
            evpn_adv_cfg.append(rtr_adv_cfg)

    def _add_virtualIPDiscovery_cfg(self, cr_obj: api_irbintf.IRBInterface, subif_cfg, node_name):
        if cr_obj.spec.virtual_ip_discovery:
            # get all vlan state matching irbinterface bridgedomain.
            vlan_filter = set()
            vlan_filter.add(f'spec.bridgeDomain={cr_obj.spec.bridge_domain}')
            vlan_state_crs = ecfg.list_crs(schema=api_vlanstate.VLANSTATE_SCHEMA, filter=list(vlan_filter))
            bif_state_crs = ecfg.list_crs(schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA, filter=list(vlan_filter))
            for vip in cr_obj.spec.virtual_ip_discovery:
                sub_if_list = []
                include_all = True
                if (vip.vlans is not None and len(vip.vlans) > 0) or (vip.bridge_interfaces is not None and len(vip.bridge_interfaces) > 0):
                    include_all = False
                log_msg(f"including all interfaes :{include_all}")
                for vlan_state_cr in vlan_state_crs:
                    vs_obj = api_vlanstate.VLANState.from_input(vlan_state_cr)
                    if (include_all) or (vip.vlans is not None and vs_obj.metadata.name in vip.vlans):
                        for sub_if in vs_obj.spec.subinterfaces:
                            if sub_if.node == node_name:
                                sub_if_list.append(f'{sub_if.node_interface}.{sub_if.subinterface_index}')

                for bif_state_cr in bif_state_crs:
                    bifs_obj = api_bridgeintfstate.BridgeInterfaceState.from_input(bif_state_cr)
                    if include_all or (vip.bridge_interfaces is not None and bifs_obj.metadata.name in vip.bridge_interfaces):
                        for sub_if in bifs_obj.spec.subinterfaces:
                            if sub_if.node == node_name:
                                sub_if_list.append(f'{sub_if.node_interface}.{sub_if.subinterface_index}')

                # add config.
                if iputils.is_ipv4(vip.address):
                    ip_tag = 'ipv4'
                    arp_nd_tag = 'arp'
                    vip_tag = 'virtual-ipv4-discovery'
                    addr_tag = 'ipv4-address'
                elif iputils.is_ipv6(vip.address):
                    ip_tag = 'ipv6'
                    arp_nd_tag = 'neighbor-discovery'
                    vip_tag = 'virtual-ipv6-discovery'
                    addr_tag = 'ipv6-address'
                else:
                    raise e.InvalidInput(f'{vip.address} not valid ipv4/ipv6 address')

                ip_conf = subif_cfg.setdefault(ip_tag, {})
                arp_nd_cfg = ip_conf.setdefault(arp_nd_tag, {})
                vip_cfg = arp_nd_cfg.setdefault(vip_tag, {})
                addr_cfg = vip_cfg.setdefault('address', [])
                vip_address = normalize_ipv6_ip_prefix_for_device_config(vip.address) if addr_tag == 'ipv6-address' else vip.address.lower()
                addr_cfg.append({
                    addr_tag: vip_address,
                    'probe-interval': 0 if vip.probe_interval_seconds is None else vip.probe_interval_seconds,
                    'probe-bridged-subinterfaces': sub_if_list,
                    'allowed-macs': [mac.upper() for mac in vip.allowed_ma_cs]
                })

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, node_if_name, node_platform, subif_index, configs):
        pass


class Srl24XXConfigHandler(SrlBase):
    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, node_if_name, node_platform, subif_index, configs):
        SrlUtils.add_ingress_egress_config_24xx(configs=configs,
                                                node_if_name=node_if_name,
                                                subif_index=subif_index,
                                                node_platform=node_platform,
                                                ingress_ref_map=ingress_ref_map,
                                                egress_ref_map=egress_ref_map)

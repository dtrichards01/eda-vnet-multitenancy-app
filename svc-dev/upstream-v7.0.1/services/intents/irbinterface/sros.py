#!/usr/bin/env python3
import eda_common as eda
import utils.exceptions as e
from utils.schema import CONFIG_SCHEMA
import json
from services.intents.common.utils import EdaUtils, SrosUtils
from common.constants import PLATFORM_SROS
from utils.log import log_msg
from services.intents.common.imports import (
    irbinterface as api_irbintf,
    bridgedomain as api_bridgedomain,
    filter as api_filter,
    Y_METADATA,
    Y_NAME,
)


class SrosBase:
    def handle_cr(self, cr_obj: api_irbintf.IRBInterface, node_cr, ingress_ref_map, egress_ref_map, v4_addrs, v6_addrs,
                  bd_configured_name, rtr_configured_name, bd_type):
        node_name = node_cr[Y_METADATA][Y_NAME]
        configs = []

        self._add_irb_config(irb_if_obj=cr_obj,
                             node_name=node_name,
                             configs=configs,
                             ingress_ref_map=ingress_ref_map,
                             egress_ref_map=egress_ref_map,
                             v4_addrs=v4_addrs,
                             v6_addrs=v6_addrs,
                             bd_configured_name=bd_configured_name,
                             rtr_configured_name=rtr_configured_name)

        self._update_vpls_config(bd_configured_name=bd_configured_name, configs=configs, bd_type=bd_type)

        # create node config cr
        eda.update_cr(schema=CONFIG_SCHEMA,
                      name=f'irbif-{cr_obj.metadata.name}-{node_name}',
                      spec={'node-endpoint': node_name, 'configs': configs})

        node_irb_info = {
            api_irbintf.constants.Y_NODE: node_name,
            api_irbintf.constants.Y_NODEINTERFACE: self._get_irb_name(bd_configured_name),
            api_irbintf.constants.Y_OPERATINGSYSTEM: PLATFORM_SROS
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

    def _get_irb_name(self, bd_name):
        return f'to-{bd_name}'

    def _add_irb_config(self, irb_if_obj: api_irbintf.IRBInterface, node_name,
                        configs, ingress_ref_map, egress_ref_map,
                        v4_addrs, v6_addrs, bd_configured_name, rtr_configured_name):
        vpls_if_cfg = {
            'vpls-name': bd_configured_name
        }

        self._add_virtualIPDiscovery_cfg(irb_if_obj=irb_if_obj)
        self._add_evpnRouteAdvertisementType_arp_cfg(irb_if_obj=irb_if_obj, vpls_if_cfg=vpls_if_cfg)

        intf_name = self._get_irb_name(bd_configured_name)
        desc = irb_if_obj.spec.description if irb_if_obj.spec.description is not None else irb_if_obj.metadata.name
        subif_cfg = {
            'interface-name': intf_name,
            'description': desc,
            'admin-state': 'enable',
            'vpls': [vpls_if_cfg]
        }

        if irb_if_obj.spec.anycast_gateway_mac:
            subif_cfg['mac'] = irb_if_obj.spec.anycast_gateway_mac.lower()

        if irb_if_obj.spec.ip_mtu:
            subif_cfg['ip-mtu'] = irb_if_obj.spec.ip_mtu

        self.add_ingress_egress_config(ingress_ref_map=ingress_ref_map,
                                       egress_ref_map=egress_ref_map,
                                       intf_name=intf_name,
                                       bridge_domain=bd_configured_name,
                                       router_name=rtr_configured_name,
                                       configs=configs)
        SrosUtils.get_subif_ipv4_config(v4_addresses=v4_addrs,
                                        bfd_obj=irb_if_obj.spec.bfd,
                                        l3proxyarpnd_obj=irb_if_obj.spec.l3_proxy_arpnd,
                                        hostroute_obj=irb_if_obj.spec.host_route_populate,
                                        v4_params=irb_if_obj.spec.ipv4,
                                        subif_cfg=subif_cfg)
        SrosUtils.get_subif_ipv6_config(v6_addresses=v6_addrs,
                                        bfd_obj=irb_if_obj.spec.bfd,
                                        l3proxyarpnd_obj=irb_if_obj.spec.l3_proxy_arpnd,
                                        hostroute_obj=irb_if_obj.spec.host_route_populate,
                                        v6_params=irb_if_obj.spec.ipv6,
                                        subif_cfg=subif_cfg)
        vprn_if_cfg = {
            'interface': [subif_cfg]
        }

        rtr_adv_cfg = SrosUtils.build_ipv6_router_adv_config(irb_if_obj.spec.ipv6)
        if len(rtr_adv_cfg) > 0:
            rtr_adv_cfg['ip-int-name'] = intf_name
            vprn_if_cfg['ipv6'] = {'router-advertisement': {
                'interface': [rtr_adv_cfg]
            }}

        log_msg(f'vpls to vprn cfg:  \n{json.dumps(vprn_if_cfg)}')
        configs.append({
            "path": f'.configure.service.vprn{{.service-name=="{rtr_configured_name}"}}',
            "config": json.dumps(vprn_if_cfg),
            "operation": "Update"})

    def _update_vpls_config(self, bd_configured_name, configs, bd_type):
        vpls_cfg = {
            "routed-vpls": {
            },
            'bgp-evpn': {
                'routes': {
                    'ip-prefix': {
                        'advertise': True,
                        'include-direct-interface-host': True
                    }
                }
            }
        }
        if bd_type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNVXLAN:
            vpls_cfg['routed-vpls']['vxlan-ipv4-tep-ecmp'] = True
        elif bd_type == api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_EVPNMPLS:
            vpls_cfg['routed-vpls']['evpn-mpls-ecmp'] = True
        configs.append({
            "path": f'.configure.service.vpls{{.service-name=="{bd_configured_name}"}}',
            "config": json.dumps(vpls_cfg),
            "operation": "Update"})

    def _add_evpnRouteAdvertisementType_arp_cfg(self, irb_if_obj: api_irbintf.IRBInterface, vpls_if_cfg):
        if irb_if_obj.spec.evpn_route_advertisement_type is not None:
            evpn_cfg = vpls_if_cfg.setdefault('evpn', {})
            if irb_if_obj.spec.evpn_route_advertisement_type.arp_static is True:
                arp_cfg = evpn_cfg.setdefault('arp', {'learn-dynamic': False})
                evpn_adv_cfg = arp_cfg.setdefault('advertise', [])
                rtr_adv_cfg = {'route-type': 'static'}
                if irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                    rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
                evpn_adv_cfg.append(rtr_adv_cfg)
            if irb_if_obj.spec.evpn_route_advertisement_type.arp_dynamic is True:
                arp_cfg = evpn_cfg.setdefault('arp', {'learn-dynamic': False})
                evpn_adv_cfg = arp_cfg.setdefault('advertise', [])
                rtr_adv_cfg = {'route-type': 'dynamic'}
                if irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                    rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
                evpn_adv_cfg.append(rtr_adv_cfg)
            if irb_if_obj.spec.evpn_route_advertisement_type.nd_static is True:
                nd_cfg = evpn_cfg.setdefault('nd', {'learn-dynamic': False})
                evpn_adv_cfg = nd_cfg.setdefault('advertise', [])
                rtr_adv_cfg = {'route-type': 'static'}
                if irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                    rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
                evpn_adv_cfg.append(rtr_adv_cfg)
            if irb_if_obj.spec.evpn_route_advertisement_type.nd_dynamic is True:
                nd_cfg = evpn_cfg.setdefault('nd', {'learn-dynamic': False})
                evpn_adv_cfg = nd_cfg.setdefault('advertise', [])
                rtr_adv_cfg = {'route-type': 'dynamic'}
                if irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is not None and irb_if_obj.spec.evpn_route_advertisement_type.rfc9135_symmetric_mode is True:
                    rtr_adv_cfg['interface-less-routing'] = {"bgp-evpn-instance": 1}
                evpn_adv_cfg.append(rtr_adv_cfg)

    def add_ingress_egress_config(self, ingress_ref_map, egress_ref_map, router_name, bridge_domain, intf_name, configs):
        if EdaUtils.contains_filter_type(ingress_ref_map=ingress_ref_map, egress_ref_map=egress_ref_map, filter_type=api_filter.ENUM_ENTRY_TYPE_MAC):
            raise e.InvalidInput('MAC Filter reference at IRBInterface is not supported on SROS platforms')
        path = f'.configure.service.vprn{{.service-name=="{router_name}"}}.interface{{.interface-name=="{intf_name}"}}.vpls{{.vpls-name=="{bridge_domain}"}}'
        SrosUtils.add_ingress_egress_config(configs=configs,
                                            path=path,
                                            filter_tag="routed-override-filter",
                                            ingress_ref_map=ingress_ref_map,
                                            egress_ref_map=egress_ref_map)

    def _add_virtualIPDiscovery_cfg(self, irb_if_obj: api_irbintf.IRBInterface):
        if irb_if_obj.spec.virtual_ip_discovery and len(irb_if_obj.spec.virtual_ip_discovery) > 0:
            raise e.InvalidInput('virtual IP discovery is not supported on SROS platforms')


class Sros23XXConfigHandler(SrosBase):
    pass

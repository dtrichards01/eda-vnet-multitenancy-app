#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import services.api.v1.pysrc.router as v1_router
import services.api.v2.pysrc.router as v2_router


def _convert_v1_type_to_v2_type(v1_as_v2_spec: dict, old_type: str):
    v1_as_v2_spec[v2_router.constants.Y_TYPE] = v2_router.ENUM_ROUTERSPEC_TYPE_SIMPLE if old_type == v1_router.ENUM_ROUTERSPECTYPE_SIMPLE else old_type
    return v1_as_v2_spec


def _convert_v1_encap_options_to_v2_encap_options(v1_as_v2_spec: dict, old_vni_pool: str | None, old_tunnel_index_pool: str | None, old_vni: int | None):
    if old_vni_pool is not None:
        v1_as_v2_spec.pop(v1_router.Y_VNIPOOL, None)
    if old_tunnel_index_pool is not None:
        v1_as_v2_spec.pop(v1_router.Y_TUNNELINDEXPOOL, None)
    if old_vni is not None:
        v1_as_v2_spec.pop(v1_router.Y_VNI, None)
    vxlan_encap_options = v2_router.RouterVXLANOptions(
        vni_pool=old_vni_pool,
        tunnel_index_pool=old_tunnel_index_pool,
        vni=old_vni,
    )
    v1_as_v2_spec.pop(v2_router.constants.Y_ENCAPOPTIONS, None)
    v1_as_v2_spec[v2_router.constants.Y_ENCAPOPTIONS] = {v2_router.constants.Y_VXLAN: vxlan_encap_options.to_input()}
    return v1_as_v2_spec


def _convert_v1_ipv4_unicast_to_v2_ipv4_unicast(v1_as_v2_bgp: dict, old_ipv4_unicast: v1_router.IPV4Unicast):
    if old_ipv4_unicast is not None:
        if old_ipv4_unicast.advertiseIPV6NextHops is not None:
            v1_as_v2_bgp[v2_router.constants.Y_IPV4UNICAST].pop(v1_router.Y_ADVERTISEIPV6NEXTHOPS)
            v1_as_v2_bgp[v2_router.constants.Y_IPV4UNICAST][v2_router.constants.Y_ADVERTISEIPV6NEXTHOPS] = old_ipv4_unicast.advertiseIPV6NextHops
        if old_ipv4_unicast.receiveIPV6NextHops is not None:
            v1_as_v2_bgp[v2_router.constants.Y_IPV4UNICAST].pop(v1_router.Y_RECEIVEIPV6NEXTHOPS)
            v1_as_v2_bgp[v2_router.constants.Y_IPV4UNICAST][v2_router.constants.Y_RECEIVEIPV6NEXTHOPS] = old_ipv4_unicast.receiveIPV6NextHops
    return v1_as_v2_bgp


def _convert_v1_export_policy_to_v2_export_policies(v1_as_v2_bgp: dict, old_export_policy: list[str]):
    if old_export_policy is not None:
        v1_as_v2_bgp.pop(v1_router.Y_EXPORTPOLICY)
        if len(old_export_policy) > 0:
            v1_as_v2_bgp[v2_router.constants.Y_EXPORTPOLICIES] = old_export_policy
    return v1_as_v2_bgp


def _convert_v1_import_policy_to_v2_import_policies(v1_as_v2_bgp: dict, old_import_policy: list[str]):
    if old_import_policy is not None:
        v1_as_v2_bgp.pop(v1_router.Y_IMPORTPOLICY)
        if len(old_import_policy) > 0:
            v1_as_v2_bgp[v2_router.constants.Y_IMPORTPOLICIES] = old_import_policy
    return v1_as_v2_bgp


def _convert_v1_min_wait_to_advertise_seconds_to_v2_min_wait_to_advertise_seconds(v1_as_v2_bgp: dict, old_min_wait_to_advertise: int | None):
    if old_min_wait_to_advertise is not None:
        v1_as_v2_bgp.pop(v1_router.Y_MINWAITTOADVERTISE)
        v1_as_v2_bgp[v2_router.constants.Y_MINWAITTOADVERTISESECONDS] = old_min_wait_to_advertise
    return v1_as_v2_bgp


def _convert_v1_bgp_to_v2_bgp(v1_as_v2_spec: dict, old_bgp: v1_router.BGP):
    if old_bgp is not None:
        v1_as_v2_bgp = v1_as_v2_spec.get(v1_router.Y_BGP, {})
        v1_as_v2_bgp = _convert_v1_ipv4_unicast_to_v2_ipv4_unicast(v1_as_v2_bgp=v1_as_v2_bgp, old_ipv4_unicast=old_bgp.ipv4Unicast)
        v1_as_v2_bgp = _convert_v1_export_policy_to_v2_export_policies(v1_as_v2_bgp=v1_as_v2_bgp, old_export_policy=old_bgp.exportPolicy)
        v1_as_v2_bgp = _convert_v1_import_policy_to_v2_import_policies(v1_as_v2_bgp=v1_as_v2_bgp, old_import_policy=old_bgp.importPolicy)
        v1_as_v2_bgp = _convert_v1_min_wait_to_advertise_seconds_to_v2_min_wait_to_advertise_seconds(v1_as_v2_bgp=v1_as_v2_bgp, old_min_wait_to_advertise=old_bgp.minWaitToAdvertise)
        v1_as_v2_spec[v2_router.constants.Y_BGP] = v1_as_v2_bgp
    return v1_as_v2_spec


def _convert_v1_iploadbalancing_to_v2_resilienthashing(v1_as_v2_spec: dict, old_iploadbalancing: v1_router.IpLoadBalancing):
    if old_iploadbalancing is not None:
        v2_resilient_hashing = v1_as_v2_spec.pop(v1_router.Y_IPLOADBALANCING)
        v2_resilient_hashing[v2_router.constants.Y_PREFIXES] = v2_resilient_hashing.pop(v1_router.Y_PREFIX, [])
        v1_as_v2_spec[v2_router.constants.Y_RESILIENTHASHING] = v2_resilient_hashing
    return v1_as_v2_spec


def _convert_v1_node_selectors_to_v2_node_selectors(v1_as_v2_spec: dict, old_node_selectors: list[str]):
    if old_node_selectors is not None:
        v1_as_v2_spec[v2_router.constants.Y_NODESELECTORS] = v1_as_v2_spec.pop(v1_router.Y_NODESELECTOR, [])
    return v1_as_v2_spec


def convert_router_spec_from_v1_to_v2(v1_spec_obj: v1_router.RouterSpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    # convert spec.type to v2.type
    v1_as_v2_spec = _convert_v1_type_to_v2_type(v1_as_v2_spec=v1_as_v2_spec, old_type=v1_spec_obj.type)
    # convert vni, vniPool, tunnelIndexPool to v2.encapOptions
    v1_as_v2_spec = _convert_v1_encap_options_to_v2_encap_options(v1_as_v2_spec=v1_as_v2_spec, old_vni_pool=v1_spec_obj.vniPool, old_tunnel_index_pool=v1_spec_obj.tunnelIndexPool, old_vni=v1_spec_obj.vni)
    # convert bgp params
    v1_as_v2_spec = _convert_v1_bgp_to_v2_bgp(v1_as_v2_spec=v1_as_v2_spec, old_bgp=v1_spec_obj.bgp)
    # convert iploadbalancing to ResilientHashing
    v1_as_v2_spec = _convert_v1_iploadbalancing_to_v2_resilienthashing(v1_as_v2_spec=v1_as_v2_spec, old_iploadbalancing=v1_spec_obj.ipLoadBalancing)
    # convert node selectors to nodeSelectors
    v1_as_v2_spec = _convert_v1_node_selectors_to_v2_node_selectors(v1_as_v2_spec=v1_as_v2_spec, old_node_selectors=v1_spec_obj.nodeSelector)
    return v1_as_v2_spec


def _convert_to_v2(v1_cr_obj: v1_router.Router):
    v2_spec = convert_router_spec_from_v1_to_v2(v1_spec_obj=v1_cr_obj.spec)
    eda.update_cr(
        schema=v2_router.ROUTER_SCHEMA,
        name=v1_cr_obj.metadata.name,
        labels=v1_cr_obj.metadata.labels,
        annotations=v1_cr_obj.metadata.annotations,
        ns=v1_cr_obj.metadata.namespace,
        spec=v2_spec
    )


def convert_from_router_v1alpha1_to_v2(input):
    log_msg('Converting Router from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_router.Router.from_input(input)
    _convert_to_v2(v1_cr_obj=v1_cr_obj)


def convert_from_router_v1_to_v2(input):
    log_msg('Converting Router from v1 to v2:', dict=input)
    v1_cr_obj = v1_router.Router.from_input(input)
    _convert_to_v2(v1_cr_obj=v1_cr_obj)

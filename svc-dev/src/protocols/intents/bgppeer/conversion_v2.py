#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import protocols.api.v1alpha1.pysrc.bgppeer as v1alpha1_bgppeer
import protocols.intents.bgppeer.conversion_v1 as conv1
import protocols.api.v1.pysrc.bgppeer as v1_bgppeer
import protocols.api.v1.pysrc.bgpcommon as v1_bgpcommon
import protocols.api.v2.pysrc.bgppeer as v2_bgppeer
import protocols.api.v2.pysrc.bgpcommon as v2_bgpcommon


def _convert_interface_kind_peer(val):
    """Map v1 interfaceKind enum to v2. Use API enum constants per rule."""
    if val == v1_bgppeer.ENUM_BGPPEERSPECINTERFACEKIND_ROUTEDINTERFACE:
        return v2_bgppeer.ENUM_BGPPEERSPEC_INTERFACE_KIND_ROUTEDINTERFACE
    if val == v1_bgppeer.ENUM_BGPPEERSPECINTERFACEKIND_IRBINTERFACE:
        return v2_bgppeer.ENUM_BGPPEERSPEC_INTERFACE_KIND_IRBINTERFACE
    return val


def _convert_remove_private_as_mode(val):
    if val == v1_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DISABLED:
        return v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DISABLED
    if val == v1_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_REPLACE:
        return v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_REPLACE
    if val == v1_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DELETE:
        return v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DELETE
    return val


def _convert_send_default_route_address_family(val):
    if val == v1_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV4_UNICAST:
        return v2_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV4UNICAST
    if val == v1_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV6_UNICAST:
        return v2_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV6UNICAST
    return val


def _timers_v1_to_v2(timers: v1_bgpcommon.Timers):
    if timers is None:  # pragma: no cover
        return None
    hold = getattr(timers, 'holdTime', None)
    keep = getattr(timers, 'keepAlive', None)
    connect = getattr(timers, 'connectRetry', None)
    min_adv = getattr(timers, 'minimumAdvertisementInterval', None)
    if hold is None and keep is None and connect is None and min_adv is None:  # pragma: no cover
        return None
    return v2_bgpcommon.Timers(
        hold_time_seconds=hold,
        keep_alive_seconds=keep,
        connect_retry_seconds=connect,
        minimum_advertisement_interval_seconds=min_adv,
    )


def _remove_private_as_v1_to_v2(rpa: v1_bgpcommon.RemovePrivateAS):
    if rpa is None:  # pragma: no cover
        return None
    ignore_peer_as = getattr(rpa, 'ignorePeerAS', None)
    leading_only = getattr(rpa, 'leadingOnly', None)
    mode = getattr(rpa, 'removePrivateASMode', None)
    return v2_bgpcommon.RemovePrivateAS(
        ignore_peer_as=ignore_peer_as if ignore_peer_as is not None else False,
        leading_only=leading_only if leading_only is not None else False,
        remove_private_as_mode=_convert_remove_private_as_mode(mode) if mode is not None else v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DISABLED,
    )


def _as_path_options_v1_to_v2(apo: v1_bgpcommon.AsPathOptions):
    if apo is None:
        return None
    allow_own = getattr(apo, 'allowOwnAS', None)
    rpa = _remove_private_as_v1_to_v2(getattr(apo, 'removePrivateAS', None))
    return v2_bgpcommon.AsPathOptions(
        allow_own_as=allow_own if allow_own is not None else 0,
        remove_private_as=rpa,
    )


def _prefix_limit_received_v1_to_v2(plr: v1_bgpcommon.PrefixLimitReceived):
    if plr is None:
        return None
    max_routes = getattr(plr, 'maxReceivedRoutes', None)
    warning = getattr(plr, 'warningThreshold', None)
    log_only = getattr(plr, 'logOnly', None)
    if max_routes is None and warning is None and log_only is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PrefixLimitReceived(
        max_received_routes=max_routes,
        warning_threshold_percent=warning,
        log_only=log_only,
    )


def _prefix_limit_accepted_v1_to_v2(pla: v1_bgpcommon.PrefixLimitAccepted):
    if pla is None:
        return None
    max_routes = getattr(pla, 'maxReceivedRoutes', None)
    warning = getattr(pla, 'warningThreshold', None)
    log_only = getattr(pla, 'logOnly', None)
    if max_routes is None and warning is None and log_only is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PrefixLimitAccepted(
        max_received_routes=max_routes,
        warning_threshold_percent=warning,
        log_only=log_only,
    )


def _prefix_limit_v1_to_v2(pl: v1_bgpcommon.PrefixLimit):
    if pl is None:  # pragma: no cover
        return None
    plr = _prefix_limit_received_v1_to_v2(getattr(pl, 'prefixLimitReceived', None))
    pla = _prefix_limit_accepted_v1_to_v2(getattr(pl, 'prefixLimitAccepted', None))
    if plr is None and pla is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PrefixLimit(
        prefix_limit_received=plr,
        prefix_limit_accepted=pla,
    )


def _ipv4_unicast_v1_to_v2(ipv4_obj: v1_bgpcommon.IPV4Unicast):
    if ipv4_obj is None:  # pragma: no cover
        return None
    return v2_bgpcommon.IPv4Unicast(
        enabled=ipv4_obj.enabled,
        advertise_ipv6_next_hops=ipv4_obj.advertiseIPV6NextHops,
        receive_ipv6_next_hops=ipv4_obj.receiveIPV6NextHops,
        prefix_limit=_prefix_limit_v1_to_v2(ipv4_obj.prefixLimit),
    )


def _ipv6_unicast_v1_to_v2(ipv6: v1_bgpcommon.IPV6Unicast):
    if ipv6 is None:  # pragma: no cover
        return None
    enabled = getattr(ipv6, 'enabled', None)
    pl = _prefix_limit_v1_to_v2(getattr(ipv6, 'prefixLimit', None))
    if enabled is None and pl is None:  # pragma: no cover
        return None
    return v2_bgpcommon.IPv6Unicast(
        enabled=enabled,
        prefix_limit=pl,
    )


def _send_default_route_v1_to_v2(sdr: v1_bgpcommon.SendDefaultRoute):
    if sdr is None:
        return None
    af = getattr(sdr, 'addressFamily', [])
    address_families = [_convert_send_default_route_address_family(a) for a in af]
    return v2_bgpcommon.SendDefaultRoute(
        address_families=address_families,
        export_policy=sdr.exportPolicy,
    )


def _peer_as_v1_to_v2(peer_as):
    if peer_as is None:  # pragma: no cover
        return None
    as_val = getattr(peer_as, 'autonomousSystem', None)
    if as_val is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PeerAS(autonomous_system=as_val)


def _local_as_v1_to_v2(local_as):
    if local_as is None:  # pragma: no cover
        return None
    as_val = getattr(local_as, 'autonomousSystem', None)
    if as_val is None:  # pragma: no cover
        return None
    prepend_global = getattr(local_as, 'prependGlobalAS', None)
    prepend_local = getattr(local_as, 'prependLocalAS', None)
    return v2_bgpcommon.LocalAS(
        autonomous_system=as_val,
        prepend_global_as=prepend_global,
        prepend_local_as=prepend_local,
    )


def convert_bgppeer_spec_from_v1_to_v2(spec):
    """Take v1 BGPPeerSpec; return v2 BGPPeerSpec via constructor. No dict; use enum constants."""
    if spec is None:  # pragma: no cover
        return None
    return v2_bgppeer.BGPPeerSpec(
        interface_kind=_convert_interface_kind_peer(spec.interfaceKind) if spec.interfaceKind else v2_bgppeer.ENUM_BGPPEERSPEC_INTERFACE_KIND_ROUTEDINTERFACE,
        interface=spec.interface,
        group=spec.group,
        description=spec.description,
        node=spec.node,
        peer_ip=spec.peerIP,
        dynamic_neighbor=spec.dynamicNeighbor,
        dynamic_neighbor_allowed_peer_a_ss=spec.dynamicNeighborAllowedPeerAS,
        ipv4_unicast=_ipv4_unicast_v1_to_v2(spec.ipv4Unicast),
        ipv6_unicast=_ipv6_unicast_v1_to_v2(spec.ipv6Unicast),
        export_policies=spec.exportPolicy,
        import_policies=spec.importPolicy,
        peer_as=_peer_as_v1_to_v2(spec.peerAS),
        local_as=_local_as_v1_to_v2(spec.localAS),
        bfd=spec.bfd,
        timers=_timers_v1_to_v2(spec.timers),
        gr_stale_route_time_seconds=spec.grStaleRouteTime,
        send_community_large=spec.sendCommunityLarge,
        send_community_standard=spec.sendCommunityStandard,
        as_path_options=_as_path_options_v1_to_v2(spec.asPathOptions),
        send_default_route=_send_default_route_v1_to_v2(spec.sendDefaultRoute),
        keychain=spec.keychain,
        cluster_id=spec.clusterID,
        local_preference=spec.localPreference,
        multi_hop_max_hop=spec.multiHopMaxHop,
        next_hop_self=spec.nextHopSelf,
        client=spec.client,
    )


def convert_from_bgppeer_v1alpha1_to_v2(input_cr):
    log_msg('Converting BGPPeer from v1alpha1 to v2:', dict=input_cr)
    v1alpha1_obj = v1alpha1_bgppeer.BGPPeer.from_input(input_cr)
    v1_obj = v1_bgppeer.BGPPeer.from_input(input_cr)
    v1spec_obj = conv1.convert_bgppeer_spec_from_v1alpha1_v1(v1alpha1_obj.spec, v1_obj.spec)
    if v1spec_obj is not None:
        v2_spec = convert_bgppeer_spec_from_v1_to_v2(v1spec_obj)
        eda.update_cr(
            schema=v2_bgppeer.BGPPEER_SCHEMA,
            name=v1_obj.metadata.name,
            labels=v1_obj.metadata.labels,
            annotations=v1_obj.metadata.annotations,
            ns=v1_obj.metadata.namespace,
            spec=v2_spec.to_input(),
        )


def convert_from_bgppeer_v1_to_v2(input_cr):
    log_msg('Converting BGPPeer from v1 to v2:', dict=input_cr)
    cr = v1_bgppeer.BGPPeer.from_input(input_cr)
    newcr = v2_bgppeer.BGPPeer.from_input(input_cr)
    newcr.spec = convert_bgppeer_spec_from_v1_to_v2(cr.spec)
    eda.update_cr(
        schema=v2_bgppeer.BGPPEER_SCHEMA,
        name=newcr.metadata.name,
        labels=newcr.metadata.labels,
        annotations=newcr.metadata.annotations,
        ns=newcr.metadata.namespace,
        spec=newcr.spec.to_input(),
    )

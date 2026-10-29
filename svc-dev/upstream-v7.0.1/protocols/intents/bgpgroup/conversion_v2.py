#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import protocols.api.v1alpha1.pysrc.bgpgroup as v1alpha1_bgpgroup
import protocols.intents.bgpgroup.conversion_v1 as conv1
import protocols.api.v1.pysrc.bgpgroup as v1_bgpgroup
import protocols.api.v1.pysrc.bgpcommon as v1_bgpcommon
import protocols.api.v2.pysrc.bgpgroup as v2_bgpgroup
import protocols.api.v2.pysrc.bgpcommon as v2_bgpcommon


def convert_remove_private_as_mode(val):
    """Map v1/v1alpha1 RemovePrivateAS mode enum to v2. Use API enum constants per rule."""
    if val == v1_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DISABLED:
        return v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DISABLED
    if val == v1_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_REPLACE:
        return v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_REPLACE
    if val == v1_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DELETE:
        return v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DELETE
    return val


def convert_send_default_route_address_family(val):
    """Map v1/v1alpha1 SendDefaultRoute address family enum to v2. Use API enum constants per rule."""
    if val == v1_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV4_UNICAST:
        return v2_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV4UNICAST
    if val == v1_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV6_UNICAST:
        return v2_bgpcommon.ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV6UNICAST
    return val  # pragma: no cover


def _timers_v1_to_v2(timers: v1_bgpgroup.Timers):
    """Take v1 Timers; return v2 Timers via constructor. Only create when source has relevant data; pass all params including None."""
    if timers is None:  # pragma: no cover
        return None
    return v2_bgpcommon.Timers(
        hold_time_seconds=timers.holdTime,
        keep_alive_seconds=timers.keepAlive,
        connect_retry_seconds=timers.connectRetry,
        minimum_advertisement_interval_seconds=timers.minimumAdvertisementInterval,
    )


def _remove_private_as_v1_to_v2(rpa: v1_bgpcommon.RemovePrivateAS):
    """Take v1 RemovePrivateAS; return v2 RemovePrivateAS via constructor. Only set when not None."""
    if rpa is None:  # pragma: no cover
        return None
    ignore_peer_as = getattr(rpa, 'ignorePeerAS', None)
    leading_only = getattr(rpa, 'leadingOnly', None)
    mode = getattr(rpa, 'removePrivateASMode', None)
    return v2_bgpcommon.RemovePrivateAS(
        ignore_peer_as=ignore_peer_as if ignore_peer_as is not None else False,
        leading_only=leading_only if leading_only is not None else False,
        remove_private_as_mode=convert_remove_private_as_mode(mode) if mode is not None else v2_bgpcommon.ENUM_REMOVEPRIVATEASMODEENUM_DISABLED,
    )


def _as_path_options_v1_to_v2(apo: v1_bgpcommon.AsPathOptions):
    """Take v1 AsPathOptions; return v2 AsPathOptions via constructor. Only set when not None."""
    if apo is None:  # pragma: no cover
        return None
    return v2_bgpcommon.AsPathOptions(
        allow_own_as=apo.allowOwnAS,  # allowOwnAS is required field
        remove_private_as=_remove_private_as_v1_to_v2(apo.removePrivateAS),
    )


def _prefix_limit_received_v1_to_v2(plr: v1_bgpcommon.PrefixLimitReceived):
    """Take v1 PrefixLimitReceived; return v2 PrefixLimitReceived. Only create when source has relevant data; pass all params including None."""
    if plr is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PrefixLimitReceived(
        max_received_routes=plr.maxReceivedRoutes,
        warning_threshold_percent=plr.warningThreshold,
        log_only=plr.logOnly,
    )


def _prefix_limit_accepted_v1_to_v2(pla: v1_bgpcommon.PrefixLimitAccepted):
    """Take v1 PrefixLimitAccepted; return v2 PrefixLimitAccepted. Only create when source has relevant data; pass all params including None."""
    if pla is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PrefixLimitAccepted(
        max_received_routes=pla.maxReceivedRoutes,
        warning_threshold_percent=pla.warningThreshold,
        log_only=pla.logOnly,
    )


def _prefix_limit_v1_to_v2(pl: v1_bgpcommon.PrefixLimit):
    """Take v1 PrefixLimit; return v2 PrefixLimit. Only create when source has relevant data; pass all params including None."""
    if pl is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PrefixLimit(
        prefix_limit_received=_prefix_limit_received_v1_to_v2(pl.prefixLimitReceived),
        prefix_limit_accepted=_prefix_limit_accepted_v1_to_v2(pl.prefixLimitAccepted),
    )


def _ipv4_unicast_v1_to_v2(ipv4_obj: v1_bgpgroup.IPV4Unicast):
    """Take v1 IPV4Unicast; return v2 IPv4Unicast. Only create when source has relevant data; pass all params including None."""
    if ipv4_obj is None:  # pragma: no cover
        return None
    return v2_bgpcommon.IPv4Unicast(
        enabled=ipv4_obj.enabled,
        advertise_ipv6_next_hops=ipv4_obj.advertiseIPV6NextHops,
        receive_ipv6_next_hops=ipv4_obj.receiveIPV6NextHops,
        prefix_limit=_prefix_limit_v1_to_v2(ipv4_obj.prefixLimit),
    )


def _ipv6_unicast_v1_to_v2(ipv6: v1_bgpgroup.IPV6Unicast):
    """Take v1 IPV6Unicast; return v2 IPv6Unicast. Only create when source has relevant data; pass all params including None."""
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
    """Take v1 SendDefaultRoute; return v2 SendDefaultRoute. Only create when source has relevant data; pass all params including None."""
    if sdr is None:  # pragma: no cover
        return None
    af = getattr(sdr, 'addressFamily', [])
    address_families = [convert_send_default_route_address_family(a) for a in af]
    return v2_bgpcommon.SendDefaultRoute(
        address_families=address_families,
        export_policy=sdr.exportPolicy,
    )


def _peer_as_v1_to_v2(peer_as):
    """Take v1 PeerAS; return v2 PeerAS via constructor. Only set when not None."""
    as_val = getattr(peer_as, 'autonomousSystem', None)
    if as_val is None:  # pragma: no cover
        return None
    return v2_bgpcommon.PeerAS(autonomous_system=as_val)


def _local_as_v1_to_v2(local_as):
    """Take v1 LocalAS; return v2 LocalAS. Only create when source has relevant data; pass all params including None."""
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


def convert_bgpgroup_spec_from_v1_to_v2(v1spec_obj: v1_bgpgroup.BGPGroupSpec) -> v2_bgpgroup.BGPGroupSpec | None:
    """Take v1 BGPGroupSpec; return v2 BGPGroupSpec. Only create when source has relevant data; pass all params including None."""
    if v1spec_obj is None:  # pragma: no cover
        return None
    return v2_bgpgroup.BGPGroupSpec(
        configured_name=v1spec_obj.configuredName,
        description=v1spec_obj.description,
        ipv4_unicast=_ipv4_unicast_v1_to_v2(v1spec_obj.ipv4Unicast),
        ipv6_unicast=_ipv6_unicast_v1_to_v2(v1spec_obj.ipv6Unicast),
        export_policies=v1spec_obj.exportPolicy,
        import_policies=v1spec_obj.importPolicy,
        peer_as=_peer_as_v1_to_v2(getattr(v1spec_obj, 'peerAS', None)),
        local_as=_local_as_v1_to_v2(getattr(v1spec_obj, 'localAS', None)),
        bfd=v1spec_obj.bfd,
        timers=_timers_v1_to_v2(v1spec_obj.timers),
        gr_stale_route_time_seconds=v1spec_obj.grStaleRouteTime,
        send_community_large=v1spec_obj.sendCommunityLarge,
        send_community_standard=v1spec_obj.sendCommunityStandard,
        as_path_options=_as_path_options_v1_to_v2(getattr(v1spec_obj, 'asPathOptions', None)),
        send_default_route=_send_default_route_v1_to_v2(getattr(v1spec_obj, 'sendDefaultRoute', None)),
        keychain=v1spec_obj.keychain,
        cluster_id=v1spec_obj.clusterID,
        local_preference=v1spec_obj.localPreference,
        multi_hop_max_hop=v1spec_obj.multiHopMaxHop,
        next_hop_self=v1spec_obj.nextHopSelf,
        client=v1spec_obj.client,
    )


def convert_from_bgpgroup_v1alpha1_to_v2(input_cr):
    log_msg('Converting BGPGroup from v1alpha1 to v2:', dict=input_cr)
    v1alpha1_obj = v1alpha1_bgpgroup.BGPGroup.from_input(input_cr)
    v1_obj = v1_bgpgroup.BGPGroup.from_input(input_cr)
    v1spec_obj = conv1.convert_bgpgroup_spec_from_v1alpha1_v1(v1alpha1_obj.spec, v1_obj.spec)
    if v1spec_obj is not None:
        v2_spec = convert_bgpgroup_spec_from_v1_to_v2(v1spec_obj)
        eda.update_cr(
            schema=v2_bgpgroup.BGPGROUP_SCHEMA,
            name=v1_obj.metadata.name,
            labels=v1_obj.metadata.labels,
            annotations=v1_obj.metadata.annotations,
            ns=v1_obj.metadata.namespace,
            spec=v2_spec.to_input() if v2_spec is not None else {},
        )


def convert_from_bgpgroup_v1_to_v2(input_cr):
    log_msg('Converting BGPGroup from v1 to v2:', dict=input_cr)
    cr = v1_bgpgroup.BGPGroup.from_input(input_cr)
    newcr = v2_bgpgroup.BGPGroup.from_input(input_cr)
    newcr.spec = convert_bgpgroup_spec_from_v1_to_v2(cr.spec)
    eda.update_cr(
        schema=v2_bgpgroup.BGPGROUP_SCHEMA,
        name=newcr.metadata.name,
        labels=newcr.metadata.labels,
        annotations=newcr.metadata.annotations,
        ns=newcr.metadata.namespace,
        spec=newcr.spec.to_input(),
    )

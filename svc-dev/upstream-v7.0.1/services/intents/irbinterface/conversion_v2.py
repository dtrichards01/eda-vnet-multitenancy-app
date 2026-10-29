#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import services.api.v1.pysrc.irbinterface as v1_irb
import services.api.v2.pysrc.irbinterface as v2_irb
import services.api.v1.pysrc.bridgedomain as v1_bd
from services.api.v2.pysrc.servicescommon import HostRouteTypePopulate
import services.api.v2.pysrc.servicescommon as v2_sc
import services.api.v1.pysrc.servicescommon as v1_sc


def convert_v1_learnUnsolicited_to_v2_learnUnsolicitedARP(old_learnUnsolicited):
    if old_learnUnsolicited != v1_irb.ENUM_IRBINTERFACESPECLEARNUNSOLICITED_NONE:
        return v2_sc.ENUM_IPV4PARAMETERS_LEARN_UNSOLICITED_ARP_ENABLED
    return v2_sc.ENUM_IPV4PARAMETERS_LEARN_UNSOLICITED_ARP_DISABLED


def convert_v1_learnUnsolicited_to_v2_learnUnsolicitedNA(old_learnUnsolicited):
    if old_learnUnsolicited == v1_irb.ENUM_IRBINTERFACESPECLEARNUNSOLICITED_GLOBAL:
        return v2_sc.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_GLOBAL
    elif old_learnUnsolicited == v1_irb.ENUM_IRBINTERFACESPECLEARNUNSOLICITED_LINK_LOCAL:
        return v2_sc.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_LINKLOCAL
    elif old_learnUnsolicited == v1_irb.ENUM_IRBINTERFACESPECLEARNUNSOLICITED_BOTH:
        return v2_sc.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_ALL
    return v2_sc.ENUM_IPV6PARAMETERS_LEARN_UNSOLICITED_NA_DISABLED


def convert_v1_ipv6prefix_to_v2_ipv6prefix(old_ipv6prefix: v1_sc.IPv6Prefix):
    return v2_sc.IPv6Prefix(
        prefix=old_ipv6prefix.prefix,
        autonomous_flag=old_ipv6prefix.autonomousFlag,
        on_link_flag=old_ipv6prefix.onLinkFlag,
        preferred_lifetime_seconds=old_ipv6prefix.preferredLifetime,
        valid_lifetime_seconds=old_ipv6prefix.validLifetime,
    )


def convert_v1_bfd_to_v2_bfd(old_bfd: v1_bd.BFD) -> v2_irb.BFD:
    return v2_irb.BFD(
        enabled=old_bfd.enabled,
        desired_min_transmit_int_ms=round(old_bfd.desiredMinTransmitInt / 1000),
        required_min_receive_int_ms=round(old_bfd.requiredMinReceive / 1000),
        detection_multiplier=old_bfd.detectionMultiplier,
        required_min_echo_receive_int_ms=round(old_bfd.minEchoReceiveInterval / 1000),
        ttl=old_bfd.ttl,
    )


def _convert_v1_virtualIPDiscovery_to_v2_virtualIPDiscovery(v1_as_v2_spec: dict, old_virtualIPDiscovery: list[v1_irb.VirtualIPDiscovery] | None):
    if old_virtualIPDiscovery is not None and len(old_virtualIPDiscovery) > 0:
        v1_as_v2_spec.pop(v1_irb.Y_VIRTUALIPDISCOVERY, None)
        v2_virtualIPDiscoveries = []
        for virtualIPDiscovery in old_virtualIPDiscovery:
            v2_virtualIPDiscovery = v2_irb.VirtualIPDiscovery(
                address=virtualIPDiscovery.address,
                vlans=virtualIPDiscovery.vlanToProbe,
                bridge_interfaces=virtualIPDiscovery.bridgeInterfaceToProbe,
                probe_interval_seconds=virtualIPDiscovery.probeInterval,
                allowed_ma_cs=virtualIPDiscovery.allowedMAC,
            ).to_input()
            v2_virtualIPDiscoveries.append(v2_virtualIPDiscovery)
        v1_as_v2_spec[v2_irb.constants.Y_VIRTUALIPDISCOVERY] = v2_virtualIPDiscoveries


def _convert_v1_hostRoutePopulate_to_v2_hostRoutes(v1_as_v2_spec: dict, old_hostRoutePopulate: v1_irb.HostRoutePopulate):
    if old_hostRoutePopulate is not None:
        v1_as_v2_spec.pop(v1_irb.Y_HOSTROUTEPOPULATE, None)
        v2_hostRoutes_dynamic = HostRouteTypePopulate(populate=old_hostRoutePopulate.dynamic) if old_hostRoutePopulate.dynamic else None
        v2_hostRoutes_static = HostRouteTypePopulate(populate=old_hostRoutePopulate.static) if old_hostRoutePopulate.static else None
        v2_hostRoutes_evpn = HostRouteTypePopulate(populate=old_hostRoutePopulate.evpn) if old_hostRoutePopulate.evpn else None
        if v2_hostRoutes_dynamic is not None or v2_hostRoutes_static is not None or v2_hostRoutes_evpn is not None:
            v1_as_v2_spec[v2_irb.constants.Y_HOSTROUTEPOPULATE] = v2_irb.HostRoutes(
                dynamic=v2_hostRoutes_dynamic,
                static=v2_hostRoutes_static,
                evpn=v2_hostRoutes_evpn
            ).to_input()


def _convert_v1_ingress_to_v2_ingress(v1_as_v2_spec: dict, old_ingress: v1_irb.Ingress):
    if old_ingress is not None:
        v1_as_v2_spec.pop(v1_irb.Y_INGRESS, None)
        v2_ingress = v2_irb.Ingress(
            filters=old_ingress.filters,
            qos_policies=old_ingress.qosPolicy,
        ).to_input()
        v1_as_v2_spec[v2_irb.constants.Y_INGRESS] = v2_ingress


def _convert_v1_egress_to_v2_egress(v1_as_v2_spec: dict, old_egress: v1_irb.Egress):
    if old_egress is not None:
        v1_as_v2_spec.pop(v1_irb.Y_EGRESS, None)
        v2_egress = v2_irb.Egress(
            filters=old_egress.filters,
            qos_policies=old_egress.qosPolicy,
        ).to_input()
        v1_as_v2_spec[v2_irb.constants.Y_EGRESS] = v2_egress


def _convert_v1_ipv4Parameters_to_v2_ipv4Parameters(v1_as_v2_spec: dict, old_ipv4Parameters: v1_irb.IPv4Parameters | None, old_arpTimeout: int | None, old_learnUnsolicited: str | None):
    if old_arpTimeout is not None or old_learnUnsolicited is not None or old_ipv4Parameters is not None:
        if old_ipv4Parameters is not None:
            v1_as_v2_spec.pop(v1_irb.Y_IPV4PARAMETERS)
        if old_arpTimeout is not None:
            v1_as_v2_spec.pop(v1_irb.Y_ARPTIMEOUT, None)
        if old_learnUnsolicited is not None:
            v1_as_v2_spec.pop(v1_irb.Y_LEARNUNSOLICITED, None)

        v2_ipv4Parameters = v2_irb.IPv4Parameters(
            arp_timeout_seconds=old_arpTimeout,
            learn_unsolicited_arp=convert_v1_learnUnsolicited_to_v2_learnUnsolicitedARP(old_learnUnsolicited),
            directed_broadcast=old_ipv4Parameters.directedBroadcast if old_ipv4Parameters is not None else None,
        ).to_input()
        v1_as_v2_spec[v2_irb.constants.Y_IPV4] = v2_ipv4Parameters


def _convert_v1_ipv6Parameters_to_v2_ipv6Parameters(v1_as_v2_spec: dict, old_unnumbered: str | None, old_ipv6RouterAdvertisement: v1_irb.IPv6RouterAdvertisement | None, old_learnUnsolicited: str | None):
    if old_unnumbered is not None or old_ipv6RouterAdvertisement is not None or old_learnUnsolicited is not None:
        v2_ipv6Parameters = v2_irb.IPv6Parameters()
        if old_unnumbered is not None:
            v1_as_v2_spec.pop(v1_irb.Y_UNNUMBERED)
            v2_ipv6Parameters.router_advertisement = v2_sc.RouterAdvertisement(
                enabled=True,
                current_hop_limit=64,
                managed_configuration_flag=False,
                other_configuration_flag=False,
                max_advertisement_interval_seconds=10,
                min_advertisement_interval_seconds=4,
                retransmit_time_ms=0,
                router_lifetime_seconds=1800,
            )
        if old_ipv6RouterAdvertisement is not None:
            v1_as_v2_spec.pop(v1_irb.Y_IPV6ROUTERADVERTISEMENT)
            v2_ipv6Parameters.router_advertisement = v2_sc.RouterAdvertisement(
                enabled=old_ipv6RouterAdvertisement.enabled,
                current_hop_limit=old_ipv6RouterAdvertisement.currentHopLimit,
                ip_mtu=old_ipv6RouterAdvertisement.ipMTU,
                managed_configuration_flag=old_ipv6RouterAdvertisement.managedConfigurationFlag,
                other_configuration_flag=old_ipv6RouterAdvertisement.otherConfigurationFlag,
                max_advertisement_interval_seconds=old_ipv6RouterAdvertisement.maxAdvertisementInterval,
                min_advertisement_interval_seconds=old_ipv6RouterAdvertisement.minAdvertisementInterval,
                reachable_time_ms=old_ipv6RouterAdvertisement.reachableTime,
                retransmit_time_ms=old_ipv6RouterAdvertisement.retransmitTime,
                router_lifetime_seconds=old_ipv6RouterAdvertisement.routerLifetime,
                prefixes=[convert_v1_ipv6prefix_to_v2_ipv6prefix(ipv6prefix) for ipv6prefix in old_ipv6RouterAdvertisement.prefixes or []],
            )
        if old_learnUnsolicited is not None:
            v1_as_v2_spec.pop(v1_irb.Y_LEARNUNSOLICITED, None)
            v2_ipv6Parameters.learn_unsolicited_na = convert_v1_learnUnsolicited_to_v2_learnUnsolicitedNA(old_learnUnsolicited)
        v1_as_v2_spec[v2_irb.constants.Y_IPV6] = v2_ipv6Parameters.to_input()


def convert_irbinterface_spec_from_v1_to_v2(v1_spec_obj: v1_irb.IRBInterfaceSpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    # convert virtualIPDiscovery to virtualIPDiscovery
    _convert_v1_virtualIPDiscovery_to_v2_virtualIPDiscovery(v1_as_v2_spec=v1_as_v2_spec, old_virtualIPDiscovery=v1_spec_obj.virtualIPDiscovery)
    # convert bfd to BFD
    if v1_spec_obj.bfd is not None:
        v1_as_v2_spec[v2_irb.constants.Y_BFD] = convert_v1_bfd_to_v2_bfd(old_bfd=v1_spec_obj.bfd).to_input()
    # convert ingress to Ingress
    _convert_v1_ingress_to_v2_ingress(v1_as_v2_spec=v1_as_v2_spec, old_ingress=v1_spec_obj.ingress)
    # convert egress to Egress
    _convert_v1_egress_to_v2_egress(v1_as_v2_spec=v1_as_v2_spec, old_egress=v1_spec_obj.egress)
    # convert hostRoutePopulate to HostRoutes
    _convert_v1_hostRoutePopulate_to_v2_hostRoutes(v1_as_v2_spec=v1_as_v2_spec, old_hostRoutePopulate=v1_spec_obj.hostRoutePopulate)
    # convert ipv4Parameters to IPv4Parameters
    _convert_v1_ipv4Parameters_to_v2_ipv4Parameters(v1_as_v2_spec=v1_as_v2_spec, old_ipv4Parameters=v1_spec_obj.ipv4Parameters, old_arpTimeout=v1_spec_obj.arpTimeout, old_learnUnsolicited=v1_spec_obj.learnUnsolicited)
    # convert ipv6Parameters to IPv6Parameters
    _convert_v1_ipv6Parameters_to_v2_ipv6Parameters(v1_as_v2_spec=v1_as_v2_spec, old_unnumbered=v1_spec_obj.unnumbered, old_ipv6RouterAdvertisement=v1_spec_obj.ipv6RouterAdvertisement, old_learnUnsolicited=v1_spec_obj.learnUnsolicited)
    return v1_as_v2_spec


def _convert_to_v2(v1_cr_obj: v1_irb.IRBInterface):
    v2_spec = convert_irbinterface_spec_from_v1_to_v2(v1_spec_obj=v1_cr_obj.spec)
    eda.update_cr(
        schema=v2_irb.IRBINTERFACE_SCHEMA,
        name=v1_cr_obj.metadata.name,
        labels=v1_cr_obj.metadata.labels,
        annotations=v1_cr_obj.metadata.annotations,
        ns=v1_cr_obj.metadata.namespace,
        spec=v2_spec
    )


def convert_from_irbinterface_v1alpha1_to_v2(input):
    log_msg('Converting IRBInterface from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_irb.IRBInterface.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    _convert_to_v2(v1_cr_obj=v1_cr_obj)


def convert_from_irbinterface_v1_to_v2(input):
    log_msg('Converting IRBInterface from v1 to v2:', dict=input)
    v1_cr_obj = v1_irb.IRBInterface.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    _convert_to_v2(v1_cr_obj=v1_cr_obj)

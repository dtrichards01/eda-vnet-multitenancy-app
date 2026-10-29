#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import services.api.v1.pysrc.routedinterface as v1_rif
import services.api.v2.pysrc.routedinterface as v2_rif
import services.api.v2.pysrc.servicescommon as sc
import services.intents.irbinterface.conversion_v2 as irb_conv


def _convert_v1_ingress_to_v2_ingress(v1_as_v2_spec: dict, old_ingress: v1_rif.Ingress):
    if old_ingress is not None:
        v1_as_v2_spec.pop(v1_rif.Y_INGRESS)
        v2_ingress = v2_rif.Ingress(
            filters=old_ingress.filters,
            qos_policies=old_ingress.qosPolicy,
        ).to_input()
        v1_as_v2_spec[v2_rif.constants.Y_INGRESS] = v2_ingress


def _convert_v1_egress_to_v2_egress(v1_as_v2_spec: dict, old_egress: v1_rif.Egress):
    if old_egress is not None:
        v1_as_v2_spec.pop(v1_rif.Y_EGRESS)
        v2_egress = v2_rif.Egress(
            filters=old_egress.filters,
            qos_policies=old_egress.qosPolicy,
        ).to_input()
        v1_as_v2_spec[v2_rif.constants.Y_EGRESS] = v2_egress


def _convert_v1_ipv4Parameters_to_v2_ipv4Parameters(v1_as_v2_spec: dict, old_ipv4Parameters: v1_rif.IPv4Parameters | None, old_arpTimeout: int | None, old_learnUnsolicited: str | None):
    if old_arpTimeout is not None or old_learnUnsolicited is not None or old_ipv4Parameters is not None:
        if old_ipv4Parameters is not None:
            v1_as_v2_spec.pop(v1_rif.Y_IPV4PARAMETERS)
        if old_arpTimeout is not None:
            v1_as_v2_spec.pop(v1_rif.Y_ARPTIMEOUT, None)
        if old_learnUnsolicited is not None:
            v1_as_v2_spec.pop(v1_rif.Y_LEARNUNSOLICITED, None)

        v2_ipv4Parameters = v2_rif.IPv4Parameters(
            arp_timeout_seconds=old_arpTimeout,
            learn_unsolicited_arp=irb_conv.convert_v1_learnUnsolicited_to_v2_learnUnsolicitedARP(old_learnUnsolicited),
            directed_broadcast=old_ipv4Parameters.directedBroadcast if old_ipv4Parameters is not None else None,
        ).to_input()
        v1_as_v2_spec[v2_rif.constants.Y_IPV4] = v2_ipv4Parameters


def _convert_v1_ipv6Parameters_to_v2_ipv6Parameters(v1_as_v2_spec: dict, old_unnumbered: str | None, old_ipv6RouterAdvertisement: v1_rif.IPv6RouterAdvertisement | None, old_learnUnsolicited: str | None):
    if old_unnumbered is not None or old_ipv6RouterAdvertisement is not None or old_learnUnsolicited is not None:
        v2_ipv6Parameters = v2_rif.IPv6Parameters()
        if old_unnumbered is not None:
            v1_as_v2_spec.pop(v1_rif.Y_UNNUMBERED)
            v2_ipv6Parameters.router_advertisement = sc.RouterAdvertisement(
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
            v1_as_v2_spec.pop(v1_rif.Y_IPV6ROUTERADVERTISEMENT)
            v2_ipv6Parameters.router_advertisement = sc.RouterAdvertisement(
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
                prefixes=[irb_conv.convert_v1_ipv6prefix_to_v2_ipv6prefix(ipv6prefix) for ipv6prefix in old_ipv6RouterAdvertisement.prefixes or []],
            )
        if old_learnUnsolicited is not None:
            v1_as_v2_spec.pop(v1_rif.Y_LEARNUNSOLICITED, None)
            v2_ipv6Parameters.learn_unsolicited_na = irb_conv.convert_v1_learnUnsolicited_to_v2_learnUnsolicitedNA(old_learnUnsolicited)
        v1_as_v2_spec[v2_rif.constants.Y_IPV6] = v2_ipv6Parameters.to_input()


def convert_routedinterface_spec_from_v1_to_v2(v1_spec_obj: v1_rif.RoutedInterfaceSpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    # convert bfd to BFD
    if v1_spec_obj.bfd is not None:
        v1_as_v2_spec[v2_rif.constants.Y_BFD] = irb_conv.convert_v1_bfd_to_v2_bfd(old_bfd=v1_spec_obj.bfd).to_input()
    # convert ingress to Ingress
    _convert_v1_ingress_to_v2_ingress(v1_as_v2_spec=v1_as_v2_spec, old_ingress=v1_spec_obj.ingress)
    # convert egress to Egress
    _convert_v1_egress_to_v2_egress(v1_as_v2_spec=v1_as_v2_spec, old_egress=v1_spec_obj.egress)
    # convert ipv4Parameters to IPv4Parameters
    _convert_v1_ipv4Parameters_to_v2_ipv4Parameters(v1_as_v2_spec=v1_as_v2_spec, old_ipv4Parameters=v1_spec_obj.ipv4Parameters, old_arpTimeout=v1_spec_obj.arpTimeout, old_learnUnsolicited=v1_spec_obj.learnUnsolicited)
    # convert ipv6Parameters to IPv6Parameters
    _convert_v1_ipv6Parameters_to_v2_ipv6Parameters(v1_as_v2_spec=v1_as_v2_spec, old_unnumbered=v1_spec_obj.unnumbered, old_ipv6RouterAdvertisement=v1_spec_obj.ipv6RouterAdvertisement, old_learnUnsolicited=v1_spec_obj.learnUnsolicited)
    return v1_as_v2_spec


def _convert_to_v2(v1_cr_obj: v1_rif.RoutedInterface):
    v2_spec = convert_routedinterface_spec_from_v1_to_v2(v1_spec_obj=v1_cr_obj.spec)
    eda.update_cr(
        schema=v2_rif.ROUTEDINTERFACE_SCHEMA,
        name=v1_cr_obj.metadata.name,
        labels=v1_cr_obj.metadata.labels,
        annotations=v1_cr_obj.metadata.annotations,
        ns=v1_cr_obj.metadata.namespace,
        spec=v2_spec
    )


def convert_from_routedinterface_v1alpha1_to_v2(input):
    log_msg('Converting RoutedInterface from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_rif.RoutedInterface.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    _convert_to_v2(v1_cr_obj=v1_cr_obj)


def convert_from_routedinterface_v1_to_v2(input):
    log_msg('Converting RoutedInterface from v1 to v2:', dict=input)
    v1_cr_obj = v1_rif.RoutedInterface.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    _convert_to_v2(v1_cr_obj=v1_cr_obj)

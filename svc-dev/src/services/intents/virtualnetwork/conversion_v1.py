#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.virtualnetwork as v1alpha1_virtualnetwork
import services.api.v1.pysrc.virtualnetwork as v1_virtualnetwork
import protocols.api.v1.pysrc.bgpcommon as bgpc
import protocols.api.v1.pysrc.bgpgroup as v1_BGPGroupSpec
import protocols.api.v1alpha1.pysrc.bgpgroup as v1alpha1_BGPGroupSpec
import protocols.api.v1.pysrc.bgppeer as v1_BGPPeerSpec
import protocols.api.v1alpha1.pysrc.bgppeer as v1alpha1_BGPPeerSpec
import protocols.api.v1.pysrc.staticroute as v1_StaticRouteSpec


def convert_v1alpha1_to_v1_cr_obj(input: dict):
    croldvnet_obj = v1alpha1_virtualnetwork.VirtualNetwork.from_input(input)
    crnewvnet_obj = v1_virtualnetwork.VirtualNetwork.from_input(input)
    if croldvnet_obj.spec is None or crnewvnet_obj.spec is None:
        return crnewvnet_obj
    old_bgpgroup_map = {}
    new_bgpgroup_map = {}
    if croldvnet_obj.spec.protocols and croldvnet_obj.spec.protocols.bgp and croldvnet_obj.spec.protocols.bgp.bgpGroups:
        old_bgpgroup_map = {grp.name: grp for grp in croldvnet_obj.spec.protocols.bgp.bgpGroups}
        new_bgpgroup_map = {grp.name: grp for grp in crnewvnet_obj.spec.protocols.bgp.bgpGroups}
        for name in old_bgpgroup_map:
            old_bgpgroup = old_bgpgroup_map[name]
            new_bgpgroup = new_bgpgroup_map[name]
            v1bgpgrp_obj = v1_BGPGroupSpec.BGPGroupSpec.from_input(new_bgpgroup.spec)
            v1alphabgpgrp_obj = v1alpha1_BGPGroupSpec.BGPGroupSpec.from_input(old_bgpgroup.spec)
            if v1alphabgpgrp_obj.ipv4Unicast and v1alphabgpgrp_obj.ipv4Unicast.maxReceivedRoutes:
                v1bgpgrp_obj.ipv4Unicast = bgpc.IPV4Unicast(enabled=v1alphabgpgrp_obj.ipv4Unicast.enabled,
                                                            advertiseIPV6NextHops=v1alphabgpgrp_obj.ipv4Unicast.advertiseIPV6NextHops,
                                                            receiveIPV6NextHops=v1alphabgpgrp_obj.ipv4Unicast.receiveIPV6NextHops,
                                                            prefixLimit=bgpc.PrefixLimit(
                                                                prefixLimitAccepted=None,
                                                                prefixLimitReceived=bgpc.PrefixLimitReceived(maxReceivedRoutes=v1alphabgpgrp_obj.ipv4Unicast.maxReceivedRoutes,
                                                                                                             warningThreshold=None,
                                                                                                             logOnly=None))
                                                            )
            if v1alphabgpgrp_obj.ipv6Unicast and v1alphabgpgrp_obj.ipv6Unicast.maxReceivedRoutes:
                v1bgpgrp_obj.ipv6Unicast = bgpc.IPV6Unicast(enabled=v1alphabgpgrp_obj.ipv6Unicast.enabled,
                                                            prefixLimit=bgpc.PrefixLimit(
                                                                prefixLimitAccepted=None,
                                                                prefixLimitReceived=bgpc.PrefixLimitReceived(maxReceivedRoutes=v1alphabgpgrp_obj.ipv6Unicast.maxReceivedRoutes,
                                                                                                             warningThreshold=None,
                                                                                                             logOnly=None))
                                                            )
            new_bgpgroup.spec = v1bgpgrp_obj.to_input()

    old_bgppeer_map = {}
    new_bgppeer_map = {}
    if croldvnet_obj.spec.protocols and croldvnet_obj.spec.protocols.bgp and croldvnet_obj.spec.protocols.bgp.bgpPeers:
        old_bgppeer_map = {peer.name: peer for peer in croldvnet_obj.spec.protocols.bgp.bgpPeers}
        new_bgppeer_map = {peer.name: peer for peer in crnewvnet_obj.spec.protocols.bgp.bgpPeers}
        for name in old_bgppeer_map:
            old_bgppeer = old_bgppeer_map[name]
            new_bgppeer = new_bgppeer_map[name]
            v1bgppeer_obj = v1_BGPPeerSpec.BGPPeerSpec.from_input(new_bgppeer.spec)
            v1alphabgppeer_obj = v1alpha1_BGPPeerSpec.BGPPeerSpec.from_input(old_bgppeer.spec)
            if v1alphabgppeer_obj.ipv4Unicast and v1alphabgppeer_obj.ipv4Unicast.maxReceivedRoutes:
                v1bgppeer_obj.ipv4Unicast = bgpc.IPV4Unicast(enabled=v1alphabgppeer_obj.ipv4Unicast.enabled,
                                                             advertiseIPV6NextHops=v1alphabgppeer_obj.ipv4Unicast.advertiseIPV6NextHops,
                                                             receiveIPV6NextHops=v1alphabgppeer_obj.ipv4Unicast.receiveIPV6NextHops,
                                                             prefixLimit=bgpc.PrefixLimit(
                                                                 prefixLimitAccepted=None,
                                                                 prefixLimitReceived=bgpc.PrefixLimitReceived(maxReceivedRoutes=v1alphabgppeer_obj.ipv4Unicast.maxReceivedRoutes,
                                                                                                              warningThreshold=None,
                                                                                                              logOnly=None))
                                                             )
            if v1alphabgppeer_obj.ipv6Unicast and v1alphabgppeer_obj.ipv6Unicast.maxReceivedRoutes:
                v1bgppeer_obj.ipv6Unicast = bgpc.IPV6Unicast(enabled=v1alphabgppeer_obj.ipv6Unicast.enabled,
                                                             prefixLimit=bgpc.PrefixLimit(
                                                                 prefixLimitAccepted=None,
                                                                 prefixLimitReceived=bgpc.PrefixLimitReceived(maxReceivedRoutes=v1alphabgppeer_obj.ipv6Unicast.maxReceivedRoutes,
                                                                                                              warningThreshold=None,
                                                                                                              logOnly=None))
                                                             )
            new_bgppeer.spec = v1bgppeer_obj.to_input()

    old_sr_map = {}
    new_sr_map = {}
    if croldvnet_obj.spec.protocols and croldvnet_obj.spec.protocols.staticRoutes:
        old_sr_map = {sr.name: sr for sr in croldvnet_obj.spec.protocols.staticRoutes}
        new_sr_map = {sr.name: sr for sr in crnewvnet_obj.spec.protocols.staticRoutes}
        for name in old_sr_map:
            old_sr = old_sr_map[name]
            new_sr = new_sr_map[name]
            newsrspec_obj = v1_StaticRouteSpec.StaticRouteSpec.from_input(old_sr.spec)
            new_sr.spec = newsrspec_obj.to_input()

    return crnewvnet_obj


def convert_from_virtualnetwork_v1alpha1(input):
    log_msg('Converting VirtualNetwork from v1alpha1 to v1:', dict=input)
    crnewvnet_obj = convert_v1alpha1_to_v1_cr_obj(input)
    eda.update_cr(
        schema=v1_virtualnetwork.VIRTUALNETWORK_SCHEMA,
        name=crnewvnet_obj.metadata.name,
        labels=crnewvnet_obj.metadata.labels,
        annotations=crnewvnet_obj.metadata.annotations,
        ns=crnewvnet_obj.metadata.namespace,
        spec=crnewvnet_obj.spec.to_input() if crnewvnet_obj.spec is not None else {}
    )

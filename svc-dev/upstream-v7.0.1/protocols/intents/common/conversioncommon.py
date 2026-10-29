#!/usr/bin/env python3
import protocols.api.v1.pysrc.bgpcommon as bgpc


def convert_from_v1alpha1(crold_spec, crnew_spec):
    if crold_spec is not None:
        if crold_spec.ipv4Unicast and crold_spec.ipv4Unicast.maxReceivedRoutes:
            v4prefixlimitreceived_obj = bgpc.PrefixLimitReceived(maxReceivedRoutes=crold_spec.ipv4Unicast.maxReceivedRoutes, warningThreshold=None, logOnly=None)
            crnew_spec.ipv4Unicast.prefixLimit = bgpc.PrefixLimit(prefixLimitAccepted=None, prefixLimitReceived=v4prefixlimitreceived_obj)
        if crold_spec.ipv6Unicast and crold_spec.ipv6Unicast.maxReceivedRoutes:
            v6prefixlimitreceived_obj = bgpc.PrefixLimitReceived(maxReceivedRoutes=crold_spec.ipv6Unicast.maxReceivedRoutes, warningThreshold=None, logOnly=None)
            crnew_spec.ipv6Unicast.prefixLimit = bgpc.PrefixLimit(prefixLimitAccepted=None, prefixLimitReceived=v6prefixlimitreceived_obj)
    return crnew_spec


def convert_from_v1alpha1_l2vpnevpn(crold_spec, crnew_spec):
    if crold_spec is not None:
        if crold_spec.l2VPNEVPN and crold_spec.l2VPNEVPN.maxReceivedRoutes:
            evpnprefixlimitreceived_obj = bgpc.PrefixLimitReceived(maxReceivedRoutes=crold_spec.l2VPNEVPN.maxReceivedRoutes, warningThreshold=None, logOnly=None)
            crnew_spec.l2VPNEVPN.prefixLimit = bgpc.PrefixLimit(prefixLimitAccepted=None, prefixLimitReceived=evpnprefixlimitreceived_obj)
    return crnew_spec

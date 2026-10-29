#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import protocols.api.v1alpha1.pysrc.bgppeer as v1alpha1_bgppeer
import protocols.api.v1.pysrc.bgppeer as v1_bgppeer
from protocols.intents.common import conversioncommon


def convert_from_bgppeer_v1alpha1(input):
    log_msg('Converting BGPPeer from v1alpha1 to v1:', dict=input)
    crold_obj = v1alpha1_bgppeer.BGPPeer.from_input(input)
    crnew_obj = v1_bgppeer.BGPPeer.from_input(input)
    # conversioncommon.convert_from_v1alpha1(crold_obj, crnew_obj=crnew_obj)
    crnew_spec = convert_bgppeer_spec_from_v1alpha1_v1(crold_obj.spec, crnew_obj.spec)
    eda.update_cr(
        schema=v1_bgppeer.BGPPEER_SCHEMA,
        name=crnew_obj.metadata.name,
        labels=crnew_obj.metadata.labels,
        annotations=crnew_obj.metadata.annotations,
        ns=crnew_obj.metadata.namespace,
        spec=crnew_spec.to_input() if crnew_spec is not None else {}
    )


def convert_bgppeer_spec_from_v1alpha1_v1(v1alpha1_spec, v1_spec) -> v1_bgppeer.BGPPeer | None:
    return conversioncommon.convert_from_v1alpha1(v1alpha1_spec, v1_spec)

# if __name__ == "__main__":
#     v1alpha1bgppeer = {
#         "apiVersion": "protocols.eda.nokia.com/v1alpha1",
#         "kind": "BGPPeer",
#         "metadata": {
#             "name": "test_bgppeer"
#         },
#         "spec": {
#             "asPathOptions": {
#                 "allowOwnAS": True,
#                 "removePrivateAS": {
#                     "ignorePeerAS": True,
#                     "leadingOnly": True,
#                     "removePrivateASMode": "REPLACE"
#                 }
#             },
#             "bfd": True,
#             "client": True,
#             "clusterID": "5.5.5.5",
#             "description": "Test bgp peer",
#             "dynamicNeighbor": True,
#             "dynamicNeighborAllowedPeerAS": [
#                 50
#             ],
#             "exportPolicy": [
#                 "bgp-export-policy"
#             ],
#             "grStaleRouteTime": 50,
#             "group": "bgpgroup",
#             "importPolicy": [
#                 "bgp-import-policy"
#             ],
#             "interface": "rif1-router1",
#             "interfaceKind": "ROUTEDINTERFACE",
#             "ipv4Unicast": {
#                 "advertiseIPV6NextHops": True,
#                 "enabled": True,
#                 "receiveIPV6NextHops": True,
#                 "maxReceivedRoutes": 200
#             },
#             "ipv6Unicast": {
#                 "enabled": True,
#                 "maxReceivedRoutes": 250
#             },
#             "keychain": "keychain1",
#             "localAS": {
#                 "autonomousSystem": 55,
#                 "prependGlobalAS": True,
#                 "prependLocalAS": True
#             },
#             "localPreference": 180,
#             "multiHopMaxHop": 30,
#             "nextHopSelf": True,
#             "node": "dut1",
#             "peerAS": {
#                 "autonomousSystem": 35
#             },
#             "sendCommunityLarge": False,
#             "sendCommunityStandard": False,
#             "sendDefaultRoute": {
#                 "addressFamily": [
#                     [
#                         "IPV4-UNICAST",
#                         "IPV6-UNICAST"
#                     ]
#                 ],
#                 "exportPolicy": "policy1"
#             },
#             "timers": {
#                 "connectRetry": 80,
#                 "holdTime": 90,
#                 "keepAlive": 95,
#                 "minimumAdvertisementInterval": 100
#             }
#         }
#     }
#     convert_from_bgppeer_v1alpha1(v1alpha1bgppeer)

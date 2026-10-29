#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import json
import services.api.v1.pysrc.virtualnetwork as v1_vnet
import services.api.v2.pysrc.virtualnetwork as v2_vnet
from services.intents.virtualnetwork.conversion_v1 import convert_v1alpha1_to_v1_cr_obj
from services.intents.router.conversion_v2 import convert_router_spec_from_v1_to_v2
from services.intents.bridgedomain.conversion_v2 import convert_bridgedomain_spec_from_v1_to_v2
from services.intents.vlan.conversion_v2 import convert_vlan_spec_from_v1_to_v2
from services.intents.bridgeinterface.conversion_v2 import convert_bridgeinterface_spec_from_v1_to_v2
from services.intents.irbinterface.conversion_v2 import convert_irbinterface_spec_from_v1_to_v2
from services.intents.routedinterface.conversion_v2 import convert_routedinterface_spec_from_v1_to_v2
from routingpolicies.intents.policy.conversion_v1 import convert_policy_spec_from_v1apha1_to_v1
from routingpolicies.intents.prefixset.conversion_v1 import convert_prefixset_spec_from_v1alpha1_v1
from protocols.intents.bgppeer.conversion_v2 import convert_bgppeer_spec_from_v1_to_v2
from protocols.intents.bgpgroup.conversion_v2 import convert_bgpgroup_spec_from_v1_to_v2
from protocols.intents.ospfarea.conversion_v2 import convert_spec_ospfarea_v1_to_v2
from protocols.intents.ospfinstance.conversion_v2 import convert_spec_ospfinstance_v1_to_v2
from protocols.intents.ospfinterface.conversion_v2 import convert_spec_ospfinterface_v1_to_v2


from routingpolicies.api.v1alpha1.pysrc import (
    policy as v1alpha1_policy,
    prefixset as v1alpha1_prefixset,
)
from protocols.api.v1.pysrc import (
    bgppeer as v1_bgppeer,
    bgpgroup as v1_bgpgroup,
    ospfarea as v1_ospfarea,
    ospfinstance as v1_ospfinstance,
    ospfinterface as v1_ospfinterface,
)

from services.intents.common.imports import (
    bgppeer,
    bgpgroup,
    policy,
    prefixset,
    staticroute,
    ospfarea,
    ospfinstance,
    ospfinterface,
)


def convert_virtualnetwork_spec_from_v1_to_v2(v1_spec_obj: v1_vnet.VirtualNetworkSpec):
    v1_spec_as_v2 = v1_spec_obj.to_input()
    # convert router spec from v1 to v2
    if v1_spec_obj.routers and len(v1_spec_obj.routers) > 0:
        converted_vnet_routers = []
        for v1_router in v1_spec_obj.routers:
            v2_router_spec = convert_router_spec_from_v1_to_v2(v1_spec_obj=v1_router.spec)
            converted_vnet_routers.append({
                v2_vnet.constants.Y_NAME: v1_router.name,
                v2_vnet.constants.Y_SPEC: v2_router_spec,
            })
        v1_spec_as_v2[v2_vnet.constants.Y_ROUTERS] = converted_vnet_routers

    # convnert bridgedomains from v1 to v2
    if v1_spec_obj.bridgeDomains and len(v1_spec_obj.bridgeDomains) > 0:
        converted_vnet_bridge_domains = []
        for v1_bridge_domain in v1_spec_obj.bridgeDomains:
            v2_bridge_domain_spec = convert_bridgedomain_spec_from_v1_to_v2(v1_spec_obj=v1_bridge_domain.spec)
            converted_vnet_bridge_domains.append({
                v2_vnet.constants.Y_NAME: v1_bridge_domain.name,
                v2_vnet.constants.Y_SPEC: v2_bridge_domain_spec,
            })
        v1_spec_as_v2[v2_vnet.constants.Y_BRIDGEDOMAINS] = converted_vnet_bridge_domains

    # convert vlans from v1 to v2
    if v1_spec_obj.vlans and len(v1_spec_obj.vlans) > 0:
        converted_vnet_vlans = []
        for v1_vlan in v1_spec_obj.vlans:
            v2_vlan_spec = convert_vlan_spec_from_v1_to_v2(v1_spec_obj=v1_vlan.spec)
            converted_vnet_vlans.append({
                v2_vnet.constants.Y_NAME: v1_vlan.name,
                v2_vnet.constants.Y_SPEC: v2_vlan_spec,
            })
        v1_spec_as_v2[v2_vnet.constants.Y_VLANS] = converted_vnet_vlans

    # convert bridgeinterfaces from v1 to v2
    if v1_spec_obj.bridgeInterfaces and len(v1_spec_obj.bridgeInterfaces) > 0:
        converted_vnet_bridge_interfaces = []
        for v1_bridge_interface in v1_spec_obj.bridgeInterfaces:
            v2_bridge_interface_spec = convert_bridgeinterface_spec_from_v1_to_v2(v1_spec_obj=v1_bridge_interface.spec)
            converted_vnet_bridge_interfaces.append({
                v2_vnet.constants.Y_NAME: v1_bridge_interface.name,
                v2_vnet.constants.Y_SPEC: v2_bridge_interface_spec,
            })
        v1_spec_as_v2[v2_vnet.constants.Y_BRIDGEINTERFACES] = converted_vnet_bridge_interfaces

    # convert irbinterfaces from v1 to v2
    if v1_spec_obj.irbInterfaces and len(v1_spec_obj.irbInterfaces) > 0:
        converted_vnet_irb_interfaces = []
        for v1_irb_interface in v1_spec_obj.irbInterfaces:
            v2_irb_interface_spec = convert_irbinterface_spec_from_v1_to_v2(v1_spec_obj=v1_irb_interface.spec)
            converted_vnet_irb_interfaces.append({
                v2_vnet.constants.Y_NAME: v1_irb_interface.name,
                v2_vnet.constants.Y_SPEC: v2_irb_interface_spec,
            })
        v1_spec_as_v2[v2_vnet.constants.Y_IRBINTERFACES] = converted_vnet_irb_interfaces

    # convert routedinterfaces from v1 to v2
    if v1_spec_obj.routedInterfaces and len(v1_spec_obj.routedInterfaces) > 0:
        converted_vnet_routed_interfaces = []
        for v1_routed_interface in v1_spec_obj.routedInterfaces:
            v2_routed_interface_spec = convert_routedinterface_spec_from_v1_to_v2(v1_spec_obj=v1_routed_interface.spec)
            converted_vnet_routed_interfaces.append({
                v2_vnet.constants.Y_NAME: v1_routed_interface.name,
                v2_vnet.constants.Y_SPEC: v2_routed_interface_spec,
            })
        v1_spec_as_v2[v2_vnet.constants.Y_ROUTEDINTERFACES] = converted_vnet_routed_interfaces

    # convert protocols from v1 to v2
    if v1_spec_obj.protocols is not None:
        v1_as_v2_protocols_spec = v1_spec_obj.protocols.to_input()
        # convnet protocols bgp from v1 to v2
        if v1_spec_obj.protocols.bgp is not None:
            v1_as_v2_bgp = v1_spec_obj.protocols.bgp.to_input()
            # convert bgp peers from v1 to v2
            if v1_spec_obj.protocols.bgp.bgpPeers and len(v1_spec_obj.protocols.bgp.bgpPeers) > 0:
                converted_vnet_bgp_peers = []
                for v1_bgp_peer_obj in v1_spec_obj.protocols.bgp.bgpPeers:
                    # spec is external object of v1alpha1_BGPPeerSpec, and it is actually dictionary in python
                    v1alpha1_bgp_peer_spec_obj = v1_bgppeer.BGPPeerSpec.from_input(v1_bgp_peer_obj.spec)
                    v2_bgp_peer_spec = convert_bgppeer_spec_from_v1_to_v2(v1alpha1_bgp_peer_spec_obj)
                    converted_vnet_bgp_peers.append({
                        v2_vnet.constants.Y_NAME: v1_bgp_peer_obj.name,
                        v2_vnet.constants.Y_SPEC: v2_bgp_peer_spec.to_input() if v2_bgp_peer_spec is not None else {},
                    })

                v1_as_v2_bgp[v2_vnet.constants.Y_BGPPEERS] = converted_vnet_bgp_peers
            if v1_spec_obj.protocols.bgp.bgpGroups and len(v1_spec_obj.protocols.bgp.bgpGroups) > 0:
                converted_vnet_bgp_groups = []
                for v1_bgp_group_obj in v1_spec_obj.protocols.bgp.bgpGroups:
                    # spec is external object of v1alpha1_BGPGroupSpec, and it is actually dictionary in python
                    v1alpha1_bgp_group_spec_obj = v1_bgpgroup.BGPGroupSpec.from_input(v1_bgp_group_obj.spec)
                    v2_bgp_group_spec = convert_bgpgroup_spec_from_v1_to_v2(v1alpha1_bgp_group_spec_obj)
                    converted_vnet_bgp_groups.append({
                        v2_vnet.constants.Y_NAME: v1_bgp_group_obj.name,
                        v2_vnet.constants.Y_SPEC: v2_bgp_group_spec.to_input() if v2_bgp_group_spec is not None else {},
                    })
                v1_as_v2_bgp[v2_vnet.constants.Y_BGPGROUPS] = converted_vnet_bgp_groups
            v1_as_v2_protocols_spec[v2_vnet.constants.Y_BGP] = v1_as_v2_bgp

        if v1_spec_obj.protocols.routingPolicies is not None:
            v1_as_v2_routing_policies = v1_spec_obj.protocols.routingPolicies.to_input()
            # convert routing policies policies from v1 to v2
            if v1_spec_obj.protocols.routingPolicies.policies and len(v1_spec_obj.protocols.routingPolicies.policies) > 0:
                converted_vnet_routing_policies = []
                for v1alpha1_routing_policy_obj in v1_spec_obj.protocols.routingPolicies.policies:
                    # spec is external object of v1alpha1_PolicySpec, and it is actually dictionary in python
                    v1alpha1_routing_policy_spec_obj = v1alpha1_policy.PolicySpec.from_input(v1alpha1_routing_policy_obj.spec)
                    v1_routing_policy_spec_obj = convert_policy_spec_from_v1apha1_to_v1(v1alpha1_routing_policy_spec_obj)
                    converted_vnet_routing_policies.append({
                        v2_vnet.constants.Y_NAME: v1alpha1_routing_policy_obj.name,
                        v2_vnet.constants.Y_SPEC: v1_routing_policy_spec_obj.to_input() if v1_routing_policy_spec_obj is not None else {},
                    })
                v1_as_v2_routing_policies[v2_vnet.constants.Y_POLICIES] = converted_vnet_routing_policies
            if v1_spec_obj.protocols.routingPolicies.prefixSets and len(v1_spec_obj.protocols.routingPolicies.prefixSets) > 0:
                converted_vnet_prefix_sets = []
                for v1alpha1_prefix_set_obj in v1_spec_obj.protocols.routingPolicies.prefixSets:
                    # spec is external object of v1alpha1_PrefixSet, and it is actually dictionary in python
                    v1alpha1_prefix_set_spec_obj = v1alpha1_prefixset.PrefixSetSpec.from_input(v1alpha1_prefix_set_obj.spec)
                    v1_prefix_set_spec_obj = convert_prefixset_spec_from_v1alpha1_v1(v1alpha1_prefix_set_spec_obj)
                    converted_vnet_prefix_sets.append({
                        v2_vnet.constants.Y_NAME: v1alpha1_prefix_set_obj.name,
                        v2_vnet.constants.Y_SPEC: v1_prefix_set_spec_obj.to_input() if v1_prefix_set_spec_obj is not None else {},
                    })
                v1_as_v2_routing_policies[v2_vnet.constants.Y_PREFIXSETS] = converted_vnet_prefix_sets
            v1_as_v2_protocols_spec[v2_vnet.constants.Y_ROUTINGPOLICIES] = v1_as_v2_routing_policies

        if v1_spec_obj.protocols.ospf and len(v1_spec_obj.protocols.ospf) > 0:
            converted_vnet_ospf = []
            for v1_ospf_obj in v1_spec_obj.protocols.ospf:
                # spec is external object of v1alpha1_OSPFInstanceSpec, and it is actually dictionary in python
                v1alpha1_ospf_instance_spec_obj = v1_ospfinstance.OSPFInstanceSpec.from_input(v1_ospf_obj.spec)
                v2_ospf_spec = convert_spec_ospfinstance_v1_to_v2(v1alpha1_ospf_instance_spec_obj)
                v2_ospf_areas = []
                for v1_ospf_area_obj in v1_ospf_obj.ospfAreas or []:
                    # spec is external object of v1alpha1_OSPFAreaSpec, and it is actually dictionary in python
                    v1alpha1_ospf_area_spec_obj = v1_ospfarea.OSPFAreaSpec.from_input(v1_ospf_area_obj.spec)
                    v2_ospf_area_spec = convert_spec_ospfarea_v1_to_v2(v1alpha1_ospf_area_spec_obj)
                    v2_ospf_areas.append({
                        v2_vnet.constants.Y_NAME: v1_ospf_area_obj.name,
                        v2_vnet.constants.Y_SPEC: v2_ospf_area_spec.to_input() if v2_ospf_area_spec is not None else {},
                    })
                v2_ospf_interfaces = []
                for v1_ospf_interface_obj in v1_ospf_obj.ospfInterfaces or []:
                    # spec is external object of v1alpha1_OSPFInterfaceSpec, and it is actually dictionary in python
                    v1alpha1_ospf_interface_spec_obj = v1_ospfinterface.OSPFInterfaceSpec.from_input(v1_ospf_interface_obj.spec)
                    v2_ospf_interface_spec = convert_spec_ospfinterface_v1_to_v2(v1alpha1_ospf_interface_spec_obj)
                    v2_ospf_interfaces.append({
                        v2_vnet.constants.Y_NAME: v1_ospf_interface_obj.name,
                        v2_vnet.constants.Y_SPEC: v2_ospf_interface_spec.to_input() if v2_ospf_interface_spec is not None else {},
                    })
                converted_vnet_ospf.append({
                    v2_vnet.constants.Y_NAME: v1_ospf_obj.name,
                    v2_vnet.constants.Y_SPEC: v2_ospf_spec.to_input() if v2_ospf_spec is not None else {},
                    v2_vnet.constants.Y_OSPFAREAS: v2_ospf_areas,
                    v2_vnet.constants.Y_OSPFINTERFACES: v2_ospf_interfaces,
                })
            v1_as_v2_protocols_spec[v2_vnet.constants.Y_OSPF] = converted_vnet_ospf
        v1_spec_as_v2[v2_vnet.constants.Y_PROTOCOLS] = v1_as_v2_protocols_spec

    return v1_spec_as_v2


def _convert_v1_to_v2(v1_cr_obj: v1_vnet.VirtualNetwork):
    v2_spec = convert_virtualnetwork_spec_from_v1_to_v2(v1_spec_obj=v1_cr_obj.spec) if v1_cr_obj.spec is not None else {}
    eda.update_cr(
        schema=v2_vnet.VIRTUALNETWORK_SCHEMA,
        name=v1_cr_obj.metadata.name,
        labels=v1_cr_obj.metadata.labels,
        annotations=v1_cr_obj.metadata.annotations,
        ns=v1_cr_obj.metadata.namespace,
        spec=v2_spec
    )


def convert_from_virtualnetwork_v1alpha1_to_v2(input):
    log_msg('Converting VirtualNetwork from v1alpha1 to v2:', dict=input)
    # spec = input.get(Y_SPEC, {})
    v1_cr_obj = convert_v1alpha1_to_v1_cr_obj(input)
    _convert_v1_to_v2(v1_cr_obj=v1_cr_obj)


def convert_from_virtualnetwork_v1_to_v2(input):
    log_msg('Converting VirtualNetwork from v1 to v2:', dict=input)
    v1_cr_obj = v1_vnet.VirtualNetwork.from_input(input)
    _convert_v1_to_v2(v1_cr_obj=v1_cr_obj)

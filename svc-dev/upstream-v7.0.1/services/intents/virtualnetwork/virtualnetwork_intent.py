#!/usr/bin/env python3
# script to handle VirtualNetwork cr
import eda_common as eda
import utils.exceptions as e
from services.intents.virtualnetwork.init import validate, init_globals_defaults
from utils.log import log_msg
from services.intents.common.utils import SUBIF_IDX_POOL_ANNOTATION
from services.intents.common.imports import (
    virtualnetwork as api_vnet,
    virtualnetworkstate as api_vnetstate,
    router as api_router,
    bridgedomain as api_bridgedomain,
    routedinterface as api_routedintf,
    irbinterface as api_irbintf,
    vlan as api_vlan,
    bridgeinterface as api_bridgeintf,
    prefixset as api_prefixset,
    policy as api_policy,
    bgpgroup as api_bgpgroup,
    bgppeer as api_bgppeer,
    ospfinstance as api_ospfinstance,
    ospfarea as api_ospfarea,
    ospfinterface as api_ospfinterface,
    isisinstance as api_isisinstance,
    isisinterface as api_isisinterface,
    staticroute as api_staticroute,
)

GROUP = 'services.eda.nokia.com'
LABEL = f'{GROUP}/virtualnetwork'


def effective_labels_and_annotations(
    parent_labels: dict[str, str] | None,
    parent_annotations: dict[str, str] | None,
    child_meta: api_vnet.VNetChildMetadata | None,
    vnet_name: str,
    subif_extra: dict[str, str] | None = None,
) -> tuple[dict[str, str], dict[str, str] | None]:
    """Resolve labels and annotations for a derived CR from parent VNet + optional child metadata.

    Add (default): merge parent labels/annotations with child; child keys win. Always set LABEL last.
    Replace: use only child labels/annotations, then set LABEL; then merge subif_extra.
    """
    use_replace = (
        child_meta is not None
        and child_meta.method == api_vnet.ENUM_VNETCHILDMETADATA_METHOD_REPLACE
    )
    if use_replace:
        labels_out = dict(child_meta.labels or {})
        annos_out = dict(child_meta.annotations or {})
    else:
        labels_out = dict(parent_labels or {})
        if child_meta and child_meta.labels:
            labels_out.update(child_meta.labels)
        annos_out = dict(parent_annotations or {})
        if child_meta and child_meta.annotations:
            annos_out.update(child_meta.annotations)
    labels_out[LABEL] = vnet_name
    if subif_extra:
        annos_out.update(subif_extra)
    if not annos_out:
        return labels_out, None
    return labels_out, annos_out


def _update_derived_cr(
    vnet: api_vnet.VirtualNetwork,
    schema,
    name: str,
    spec,
    child_meta: api_vnet.VNetChildMetadata | None,
    *,
    subif_extra: dict[str, str] | None = None,
    with_subif: bool = False,
) -> None:
    lbs, ann = effective_labels_and_annotations(
        vnet.metadata.labels,
        vnet.metadata.annotations,
        child_meta,
        vnet.metadata.name,
        subif_extra if with_subif else None,
    )
    kwargs = {'schema': schema, 'name': name, 'spec': spec, 'labels': lbs}
    if ann is not None:
        kwargs['annotations'] = ann
    eda.update_cr(**kwargs)


def process_cr(cr):
    log_msg('VirtualNetwork CR:', dict=cr)
    cr_obj = api_vnet.VirtualNetwork.from_input(cr)
    if cr_obj.spec is None:
        return
    validate(cr_obj)
    init_globals_defaults(cr_obj)
    router_names = []
    bridgedomain_names = []

    routed_intfs = []
    irb_intfs = []
    vlans = []
    bridge_intfs = []
    bgp_peers = []
    # construct ospf instance if to area to interfaces mapping
    # [{name: inst1, version: v2, areas: [{id: 5.3.2.2, interfaces: [if1, if2]}]}]
    ospf_instances = []
    # construct isis instance to interfaces mapping
    # [{name: inst1, interfaces: [if1, if2]}]
    # isis_instances = []

    if cr_obj.metadata.labels is None:
        cr_obj.metadata.labels = {LABEL: cr_obj.metadata.name}
    else:
        cr_obj.metadata.labels[LABEL] = cr_obj.metadata.name

    subif_annotations: dict[str, str] = {}
    if cr_obj.metadata.annotations and cr_obj.metadata.annotations.get(SUBIF_IDX_POOL_ANNOTATION, None):
        subif_annotations = {
            SUBIF_IDX_POOL_ANNOTATION: cr_obj.metadata.annotations.get(SUBIF_IDX_POOL_ANNOTATION)
        }
    subif_extra = subif_annotations if subif_annotations else None

    # create router CRs from list of Routers
    if cr_obj.spec.routers:
        for rtr in cr_obj.spec.routers:
            router_names.append(rtr.name)
            _update_derived_cr(cr_obj, api_router.ROUTER_SCHEMA, rtr.name, rtr.spec.to_input(), rtr.metadata)

    # create bridgeDomain CRs from list of bridgeDomains
    if cr_obj.spec.bridge_domains:
        for bd_obj in cr_obj.spec.bridge_domains:
            bridgedomain_names.append(bd_obj.name)
            _update_derived_cr(
                cr_obj, api_bridgedomain.BRIDGEDOMAIN_SCHEMA, bd_obj.name, bd_obj.spec.to_input(), bd_obj.metadata
            )

    # create routedInterface CRs from list of routedInterfaces
    if cr_obj.spec.routed_interfaces:
        for rtr_intf in cr_obj.spec.routed_interfaces:
            if rtr_intf.spec.router is not None and rtr_intf.spec.router not in router_names:  # pragma: no cover
                raise e.MissingDependency('Router', rtr_intf.spec.router)
            routed_intfs.append(rtr_intf.name)
            _update_derived_cr(
                cr_obj,
                api_routedintf.ROUTEDINTERFACE_SCHEMA,
                rtr_intf.name,
                rtr_intf.spec.to_input(),
                rtr_intf.metadata,
                subif_extra=subif_extra,
                with_subif=True,
            )

    # create irbInterface CRs from list of irbInterfaces
    if cr_obj.spec.irb_interfaces:
        for irb_intf in cr_obj.spec.irb_interfaces:
            if irb_intf.spec.router is not None and irb_intf.spec.router not in router_names:  # pragma: no cover
                raise e.MissingDependency('Router', irb_intf.spec.router)
            if irb_intf.spec.bridge_domain is not None and irb_intf.spec.bridge_domain not in bridgedomain_names:  # pragma: no cover
                raise e.MissingDependency('BridgeDomain', irb_intf.spec.bridge_domain)
            irb_intfs.append(irb_intf.name)
            _update_derived_cr(
                cr_obj, api_irbintf.IRBINTERFACE_SCHEMA, irb_intf.name, irb_intf.spec.to_input(), irb_intf.metadata
            )

    # create vlan CRs from list of vlans
    if cr_obj.spec.vlans:
        for vlan_obj in cr_obj.spec.vlans:
            if vlan_obj.spec.bridge_domain is not None and vlan_obj.spec.bridge_domain not in bridgedomain_names:  # pragma: no cover
                raise e.MissingDependency('BridgeDomain', vlan_obj.spec.bridge_domain)
            vlans.append(vlan_obj.name)
            _update_derived_cr(
                cr_obj,
                api_vlan.VLAN_SCHEMA,
                vlan_obj.name,
                vlan_obj.spec.to_input(),
                vlan_obj.metadata,
                subif_extra=subif_extra,
                with_subif=True,
            )

    # create BridgeInterface CRs from list of BridgeInterfaces
    if cr_obj.spec.bridge_interfaces:
        for brif_obj in cr_obj.spec.bridge_interfaces:
            if brif_obj.spec.bridge_domain is not None and brif_obj.spec.bridge_domain not in bridgedomain_names:  # pragma: no cover
                raise e.MissingDependency('BridgeDomain', brif_obj.spec.bridge_domain)
            bridge_intfs.append(brif_obj.name)
            _update_derived_cr(
                cr_obj,
                api_bridgeintf.BRIDGEINTERFACE_SCHEMA,
                brif_obj.name,
                brif_obj.spec.to_input(),
                brif_obj.metadata,
                subif_extra=subif_extra,
                with_subif=True,
            )

    if cr_obj.spec.protocols and cr_obj.spec.protocols.routing_policies:
        # create PrefixSet CRs from list of prefixSets
        if cr_obj.spec.protocols.routing_policies.prefix_sets:
            for pfxset_obj in cr_obj.spec.protocols.routing_policies.prefix_sets:
                _update_derived_cr(
                    cr_obj,
                    api_prefixset.PREFIXSET_SCHEMA,
                    pfxset_obj.name,
                    pfxset_obj.spec.to_input(),
                    pfxset_obj.metadata,
                )
        # create Policy CRs from list of policies
        if cr_obj.spec.protocols.routing_policies.policies:
            if cr_obj.spec.protocols.routing_policies.policies:
                for policy_obj in cr_obj.spec.protocols.routing_policies.policies:
                    _update_derived_cr(
                        cr_obj,
                        api_policy.POLICY_SCHEMA,
                        policy_obj.name,
                        policy_obj.spec.to_input(),
                        policy_obj.metadata,
                    )

    if cr_obj.spec.protocols and cr_obj.spec.protocols.bgp:
        # create BGPGroup CRs from list of groups
        if cr_obj.spec.protocols.bgp.bgp_groups:
            for grp_obj in cr_obj.spec.protocols.bgp.bgp_groups:
                _update_derived_cr(
                    cr_obj, api_bgpgroup.BGPGROUP_SCHEMA, grp_obj.name, grp_obj.spec.to_input(), grp_obj.metadata
                )
        # create BGPPeers CRs from list of neighbors
        if cr_obj.spec.protocols.bgp.bgp_peers:
            for peer_obj in cr_obj.spec.protocols.bgp.bgp_peers:
                bgp_peers.append(peer_obj.name)
                _update_derived_cr(
                    cr_obj, api_bgppeer.BGPPEER_SCHEMA, peer_obj.name, peer_obj.spec.to_input(), peer_obj.metadata
                )

    if cr_obj.spec.protocols and cr_obj.spec.protocols.ospf:
        # create OSPF instance CRs
        for inst_obj in cr_obj.spec.protocols.ospf:
            if inst_obj.name not in [inst['name'] for inst in ospf_instances]:
                ospf_instances.append({'name': inst_obj.name, 'version': inst_obj.spec.version, 'areas': []})
            _update_derived_cr(
                cr_obj,
                api_ospfinstance.OSPFINSTANCE_SCHEMA,
                inst_obj.name,
                inst_obj.spec.to_input(),
                inst_obj.metadata,
            )
            # create OSPFArea CRs from the ospf instance
            # keep area to areaid map
            area_id_map = {}
            if inst_obj.ospf_areas:
                instance = next(inst for inst in ospf_instances if inst['name'] == inst_obj.name)
                for area_obj in inst_obj.ospf_areas:
                    if area_obj.spec.area_id not in [area['id'] for area in instance['areas']]:
                        area_id_map[area_obj.name] = area_obj.spec.area_id
                        instance['areas'].append({'id': area_obj.spec.area_id, 'interfaces': []})
                    _update_derived_cr(
                        cr_obj,
                        api_ospfarea.OSPFAREA_SCHEMA,
                        area_obj.name,
                        area_obj.spec.to_input(),
                        area_obj.metadata,
                    )
            # create OSPFInterface CRs from the ospf instance
            if inst_obj.ospf_interfaces:
                for intf_obj in inst_obj.ospf_interfaces:
                    area_id = area_id_map.get(intf_obj.spec.ospf_area, None)
                    if area_id is None:  # pragma: no cover
                        raise e.MissingDependency('OSPFArea', intf_obj.spec.ospf_area)
                    area = next(ar for ar in instance['areas'] if ar['id'] == area_id)
                    area['interfaces'].append(intf_obj.name)
                    _update_derived_cr(
                        cr_obj,
                        api_ospfinterface.OSPFINTERFACE_SCHEMA,
                        intf_obj.name,
                        intf_obj.spec.to_input(),
                        intf_obj.metadata,
                    )

    if cr_obj.spec.protocols and cr_obj.spec.protocols.isis:
        # create ISIS instance CR
        _update_derived_cr(
            cr_obj,
            api_isisinstance.ISISINSTANCE_SCHEMA,
            cr_obj.spec.protocols.isis.name,
            cr_obj.spec.protocols.isis.spec.to_input(),
            cr_obj.spec.protocols.isis.metadata,
        )
        # create ISISInterface CRs from the isis instance
        if cr_obj.spec.protocols.isis.isis_interfaces:
            for intf_obj in cr_obj.spec.protocols.isis.isis_interfaces:
                _update_derived_cr(
                    cr_obj,
                    api_isisinterface.ISISINTERFACE_SCHEMA,
                    intf_obj.name,
                    intf_obj.spec.to_input(),
                    intf_obj.metadata,
                )

    if cr_obj.spec.protocols and cr_obj.spec.protocols.static_routes:
        # create StaticRoute CRs from list of staticRoutes
        for sr_obj in cr_obj.spec.protocols.static_routes:
            if sr_obj.spec.router is not None and sr_obj.spec.router not in router_names:  # pragma: no cover
                raise e.MissingDependency('Router', sr_obj.spec.router)
            _update_derived_cr(
                cr_obj, api_staticroute.STATICROUTE_SCHEMA, sr_obj.name, sr_obj.spec.to_input(), sr_obj.metadata
            )
    state_spec = {
        api_vnetstate.constants.Y_ROUTERS: router_names,
        api_vnetstate.constants.Y_BRIDGEDOMAINS: bridgedomain_names,
        api_vnetstate.constants.Y_IRBINTERFACES: irb_intfs,
        api_vnetstate.constants.Y_ROUTEDINTERFACES: routed_intfs,
        api_vnetstate.constants.Y_VLANS: vlans,
        api_vnetstate.constants.Y_BRIDGEINTERFACES: bridge_intfs,
        api_vnetstate.constants.Y_BGPPEERS: bgp_peers,
        api_vnetstate.constants.Y_OSPFINSTANCES: ospf_instances
    }

    # create virtualnetwork state CR.
    eda.update_cr(
        schema=api_vnetstate.VIRTUALNETWORKSTATE_SCHEMA,
        name=cr_obj.metadata.name,
        spec=state_spec,
        labels=cr_obj.metadata.labels)

#!/usr/bin/env python3
# script to handle BridgeInterface cr
import eda_config as ecfg
import eda_common as eda
import utils.exceptions as e
import utils.node_utils as nutils
from services.intents.bridgeinterface.init import validate, init_globals_defaults
from services.intents.bridgeinterface.handlers import get_config_handler
from services.intents.common.utils import EdaUtils
from services.intents.common import tenancy
from utils.log import log_msg
import interfaces.intents.common.utils as ifutils
from services.intents.common.imports import (
    bridgeinterface as api_bridgeintf,
    bridgedomain as api_bridgedomain,
    bridgeinterfacestate as api_bridgeintfstate,
    interfacestate as api_intfstate,
    bridgedomaindeployment as api_bridgedomaindepl,
    irbinterface as api_irbintf,
)


def process_cr(cr):
    log_msg('BridgeInterface CR:', dict=cr)
    cr_obj = api_bridgeintf.BridgeInterface.from_input(cr)
    validate(cr_obj)
    init_globals_defaults(cr_obj)
    node_intfs_infos = {}
    if_ns = cr_obj.spec.interface_namespace or None
    if if_ns == cr_obj.metadata.namespace:
        if_ns = None
    if if_ns is not None:
        if cr_obj.spec.uplink is not None:
            raise e.InvalidInput('uplink is not supported with interfaceNamespace')
        if cr_obj.spec.ingress is not None or cr_obj.spec.egress is not None:
            raise e.InvalidInput('ingress/egress policies are not supported with interfaceNamespace')
    xns_args = {'config_ns': if_ns, 'owner_ns': cr_obj.metadata.namespace} if if_ns else {}

    # get bridge domain cr for configured name
    bd_cr = ecfg.get_cr(schema=api_bridgedomain.BRIDGEDOMAIN_SCHEMA, name=cr_obj.spec.bridge_domain)
    if not bd_cr:  # pragma: no cover
        raise e.MissingDependency('BridgeDomain', cr_obj.spec.bridge_domain)
    bd_cr_obj = api_bridgedomain.BridgeDomain.from_input(bd_cr)
    bd_configured_name = bd_cr_obj.spec.configured_name if bd_cr_obj.spec.configured_name else cr_obj.spec.bridge_domain
    if if_ns is not None:
        tenancy.check_interface_grant(platform_ns=if_ns, tenant_ns=cr_obj.metadata.namespace,
                                      interface=cr_obj.spec.interface, vlan_id=cr_obj.spec.vlan_id)

    # get interface CR.
    if_cr = ecfg.get_cr(schema=api_intfstate.INTERFACESTATE_SCHEMA, name=cr_obj.spec.interface, ns=if_ns)
    if not if_cr:  # pragma: no cover
        raise e.MissingDependency(type='InterfaceState', name=cr_obj.spec.interface)
    if if_cr[api_intfstate.constants.Y_SPEC][api_intfstate.constants.Y_ROLE] == api_intfstate.ENUM_INTERFACESTATESPEC_ROLE_LOOPBACK:
        raise e.InvalidInput('invalid interface type, loopback interface is not supported.')

    if_state_obj = api_intfstate.InterfaceState.from_input(if_cr)
    for node, if_info in ifutils.get_node_if_info(if_state_cr=if_cr).items():
        node_intfs = node_intfs_infos.setdefault(node, [])
        node_intfs.append(if_info)
        if if_ns is None:
            EdaUtils.create_anycast_vtep_resources(if_state_obj, node)

    log_msg('**node_intfs_infos:', dict=node_intfs_infos)

    processed_nodes = []
    local_uplinks_node_infos = {}
    remote_uplinks_node_infos = {}
    up_sub_if_list = []
    if cr_obj.spec.uplink is not None:
        EdaUtils.get_uplink_infos(cr_obj=cr_obj, local_uplinks_node_infos=local_uplinks_node_infos, remote_uplinks_node_infos=remote_uplinks_node_infos)
        # get ingress and egress references
        upl_ingress_ref_map, upl_egress_ref_map = EdaUtils.get_aclqos_references(ingress=cr_obj.spec.uplink.ingress, egress=cr_obj.spec.uplink.egress)
        # for all remote nodes, create simple bridgedomain deployment.
        for remote_node, remote_node_infos in remote_uplinks_node_infos.items():
            EdaUtils.create_bridgedomain_deployment(bridgeDomain=cr_obj.spec.bridge_domain, node_name=remote_node, bd_type=api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE)
            node_cr = nutils.get_node(name=remote_node)
            if node_cr is not None:
                config_handler = get_config_handler(node_cr)
                up_sub_if_list = up_sub_if_list + config_handler.handle_cr(cr_obj=cr_obj,
                                                                           bd_configured_name=bd_configured_name,
                                                                           node_cr=node_cr,
                                                                           intf_infos=remote_node_infos,
                                                                           ingress_ref_map={},
                                                                           egress_ref_map={},
                                                                           handle_uplink=True,
                                                                           bridge_domain_type=bd_cr_obj.spec.type)
            processed_nodes.append(remote_node)

        # for all local nodes, create bridgedomain deployment with configured type
        for local_node, local_node_infos in local_uplinks_node_infos.items():
            node_cr = nutils.get_node(name=local_node)
            if node_cr is not None:
                EdaUtils.create_ingress_egress_deployments(ingress_ref_map=upl_ingress_ref_map, egress_ref_map=upl_egress_ref_map, node_name=local_node)
                EdaUtils.create_bridgedomain_deployment(bridgeDomain=cr_obj.spec.bridge_domain, node_name=local_node)
                config_handler = get_config_handler(node_cr)
                up_sub_if_list = up_sub_if_list + config_handler.handle_cr(cr_obj=cr_obj,
                                                                           bd_configured_name=bd_configured_name,
                                                                           node_cr=node_cr,
                                                                           intf_infos=local_node_infos,
                                                                           ingress_ref_map=upl_ingress_ref_map,
                                                                           egress_ref_map=upl_egress_ref_map,
                                                                           handle_uplink=True,
                                                                           bridge_domain_type=bd_cr_obj.spec.type)
            processed_nodes.append(local_node)

    sub_if_list = []
    # get ingress and egress references
    ingress_ref_map, egress_ref_map = EdaUtils.get_aclqos_references(ingress=cr_obj.spec.ingress, egress=cr_obj.spec.egress)

    for node_name, intf_infos in node_intfs_infos.items():
        node_cr = nutils.get_node(name=node_name, ns=if_ns)
        if node_cr is not None:
            EdaUtils.create_ingress_egress_deployments(ingress_ref_map=ingress_ref_map,
                                                       egress_ref_map=egress_ref_map,
                                                       node_name=node_name)
            if node_name not in remote_uplinks_node_infos and node_name not in local_uplinks_node_infos:
                EdaUtils.create_bridgedomain_deployment(bridgeDomain=cr_obj.spec.bridge_domain, node_name=node_name, node_namespace=if_ns)

            config_handler = get_config_handler(node_cr)
            if if_ns is not None and node_cr['spec'].get('operatingSystem') not in ('srl', 'sros'):
                raise e.InvalidInput('interfaceNamespace is supported only for SR Linux and SR OS nodes')
            sub_if_list = sub_if_list + config_handler.handle_cr(cr_obj=cr_obj,
                                                                 bd_configured_name=bd_configured_name,
                                                                 node_cr=node_cr,
                                                                 intf_infos=intf_infos,
                                                                 ingress_ref_map=ingress_ref_map,
                                                                 egress_ref_map=egress_ref_map,
                                                                 handle_uplink=False,
                                                                 bridge_domain_type=bd_cr_obj.spec.type,
                                                                 **xns_args)
        processed_nodes.append(node_name)

    # create bridgeinterfacestate CR
    spec = {
        api_bridgeintfstate.constants.Y_BRIDGEDOMAIN: cr_obj.spec.bridge_domain,
        api_bridgeintfstate.constants.Y_BRIDGEDOMAINCONFIGUREDNAME: bd_configured_name,
        api_bridgeintfstate.constants.Y_SUBINTERFACES: sub_if_list
    }
    if len(up_sub_if_list) > 0:
        spec[api_bridgeintfstate.constants.Y_UPLINKS] = up_sub_if_list

    bis_labels = dict(cr_obj.metadata.labels or {})
    if if_ns is not None:
        bis_labels['tenancy.dtrichards01.github.io/node-namespace'] = if_ns
    eda.update_cr(
        schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA,
        name=cr_obj.metadata.name,
        spec=spec,
        labels=bis_labels or None)
    # get IRB interface if any
    f1 = set()
    f1.add(f'spec.bridgeDomain={cr_obj.spec.bridge_domain}')
    # get irb interface, there must be only one.
    irb_crs = ecfg.list_crs(schema=api_irbintf.IRBINTERFACE_SCHEMA, filter=list(f1))
    irb_obj = api_irbintf.IRBInterface.from_input(irb_crs[0]) if len(irb_crs) == 1 else None
    if if_ns is not None:
        return
    EdaUtils.create_edge_interfaces(sub_interfaces=sub_if_list,
                                    if_obj=irb_obj,
                                    bridge_domain=cr_obj.spec.bridge_domain,
                                    cr_labels=cr_obj.metadata.labels)

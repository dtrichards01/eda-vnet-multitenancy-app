#!/usr/bin/env python3
# script to handle RouterDeployment cr
import eda_config as ecfg
import eda_common as eda
import json
import utils.exceptions as e
import utils.node_utils as nutils
from services.intents.routerdeployment.handlers import get_config_handler
from routing.intents.common.utils import is_only_spaces
from utils.log import log_msg
from common.constants import TAG_OS
from services.intents.common.utils import EdaUtils
from services.intents.common.imports import (
    routerdeployment as api_routerdepl,
    router as api_router,
    stateconfig as api_stateconfig,
    rp_policydeployment as api_routingplcydepl,
    keychaindeployment as api_keychaindepl,
    Y_METADATA,
    Y_NAME,
)


def process_cr(cr):
    log_msg('RouterDeployment CR:', dict=cr)
    cr_obj = api_routerdepl.RouterDeployment.from_input(cr)
    # get router CR
    router_cr = ecfg.get_cr(schema=api_router.ROUTER_SCHEMA, name=cr_obj.spec.router)
    if not router_cr:  # pragma: no cover
        raise e.MissingDependency('Router', cr_obj.spec.router)
    rtr_cr_obj = api_router.Router.from_input(router_cr)
    rtr_allocations = EdaUtils.get_router_allocations(rtr_cr_obj=rtr_cr_obj)

    # get node CR.
    node_cr = nutils.get_node(name=cr_obj.spec.node)
    if node_cr is not None:
        create_keychain_deploymentcrs(router_obj=rtr_cr_obj, node_name=cr_obj.spec.node)
        create_policy_deploymentcrs(router_obj=rtr_cr_obj, node_cr=node_cr)
        config_handler = get_config_handler(node_cr)
        config_handler.handle_cr(cr_obj=cr_obj, node_cr=node_cr, rtr_cr_obj=rtr_cr_obj, allocations=rtr_allocations)
        # add node to state db.
        path = f'.apps.router{{.name=="{cr_obj.spec.router}"}}.node{{.name=="{cr_obj.spec.node}"}}'
        state_config_spec = {
            'configs': [{'path': path, 'config': json.dumps({'name': cr_obj.spec.node, 'operatingSystem': node_cr['spec'].get(TAG_OS)})}]
        }
        eda.update_cr(
            schema=api_stateconfig.STATECONFIG_SCHEMA,
            name=cr_obj.metadata.name,
            spec=state_config_spec)


def create_keychain_deploymentcrs(router_obj: api_router.Router, node_name):
    if router_obj.spec.bgp and router_obj.spec.bgp.keychain and is_only_spaces(router_obj.spec.bgp.keychain) is False:
        keychain_deployment_spec = {}
        keychain_deployment_spec['node'] = node_name
        keychain_deployment_spec['keychain'] = router_obj.spec.bgp.keychain
        eda.update_cr(
            schema=api_keychaindepl.KEYCHAINDEPLOYMENT_SCHEMA,
            name=f'keychain-{router_obj.spec.bgp.keychain}-node-{node_name}',
            spec=keychain_deployment_spec)


def create_policy_deploymentcrs(router_obj: api_router.Router, node_cr):
    node_name = node_cr[Y_METADATA][Y_NAME]
    policy_name_set = set()
    if router_obj.spec.bgp and router_obj.spec.bgp.export_policies:
        for policy in router_obj.spec.bgp.export_policies:
            if is_only_spaces(policy):  # pragma: no cover
                continue
            else:
                policy_name_set.add(policy)
    if router_obj.spec.bgp and router_obj.spec.bgp.import_policies:
        for policy in router_obj.spec.bgp.import_policies:
            if is_only_spaces(policy):  # pragma: no cover
                continue
            else:
                policy_name_set.add(policy)
    if router_obj.spec.bgp:
        bgp = router_obj.spec.bgp
        for af in (bgp.ipv4_unicast, bgp.ipv6_unicast):
            if af is None:
                continue
            if af.export_policies:
                for policy in af.export_policies:
                    if is_only_spaces(policy):  # pragma: no cover
                        continue
                    policy_name_set.add(policy)
            if af.import_policies:
                for policy in af.import_policies:
                    if is_only_spaces(policy):  # pragma: no cover
                        continue
                    policy_name_set.add(policy)
    for policy_name in policy_name_set:
        policy_deployment_spec = {}
        policy_deployment_spec['node'] = node_name
        policy_deployment_spec['policy'] = policy_name
        eda.update_cr(
            schema=api_routingplcydepl.POLICYDEPLOYMENT_SCHEMA,
            name=f'policy-{policy_name}-node-{node_name}',
            spec=policy_deployment_spec)

#!/usr/bin/env python3
# script to handle BridgeDomainDeployment cr
import eda_config as ecfg
import eda_common as eda
import json
import utils.exceptions as e
import utils.node_utils as nutils
from services.intents.bridgedomaindeployment.handlers import get_config_handler
from utils.log import log_msg
from common.constants import TAG_OS
from services.intents.common.utils import EdaUtils
from services.intents.common import tenancy
from services.intents.common.imports import bridgedomaindeployment as api_bridgedomaindepl
from services.intents.common.imports import bridgedomain as api_bridgedomain
from services.intents.common.imports import stateconfig as api_stateconfig


def process_cr(cr):
    log_msg('BridgeDomainDeployment CR:', dict=cr)
    cr_obj = api_bridgedomaindepl.BridgeDomainDeployment.from_input(cr)
    # get bridgedomain CR
    bd_cr = ecfg.get_cr(schema=api_bridgedomain.BRIDGEDOMAIN_SCHEMA, name=cr_obj.spec.bridge_domain)
    if not bd_cr:  # pragma: no cover
        raise e.MissingDependency('BridgeDomain', cr_obj.spec.bridge_domain)
    bd_cr_obj = api_bridgedomain.BridgeDomain.from_input(bd_cr)
    bd_allocations = EdaUtils.get_bridge_domain_allocations(bd_cr_obj=bd_cr_obj)

    # get node CR.
    node_ns = (cr.get('spec') or {}).get('nodeNamespace') or None
    if node_ns == cr_obj.metadata.namespace:
        node_ns = None
    if node_ns is not None:
        tenancy.check_allocations(platform_ns=node_ns, tenant_ns=cr_obj.metadata.namespace,
                                  bd_cr_obj=bd_cr_obj, allocations=bd_allocations)
    node_cr = nutils.get_node(name=cr_obj.spec.node, ns=node_ns)
    if node_cr is not None:
        config_handler = get_config_handler(node_cr)
        if node_ns is None:
            config_handler.handle_cr(cr_obj=cr_obj, node_cr=node_cr, bd_cr_obj=bd_cr_obj, allocations=bd_allocations)
        elif node_cr['spec'].get(TAG_OS) in ('srl', 'sros'):
            config_handler.handle_cr(cr_obj=cr_obj, node_cr=node_cr, bd_cr_obj=bd_cr_obj, allocations=bd_allocations,
                                     config_ns=node_ns, owner_ns=cr_obj.metadata.namespace)
        else:
            raise e.InvalidInput('nodeNamespace is supported only for SR Linux and SR OS nodes')

        path = f'.apps.bridgedomain{{.name=="{cr_obj.spec.bridge_domain}"}}.node{{.name=="{cr_obj.spec.node}"}}'
        state_config_spec = {
            'configs': [{'path': path, 'config': json.dumps(dict({'name': cr_obj.spec.node, 'operatingSystem': node_cr['spec'].get(TAG_OS)},
                                                                 **({'nodeNamespace': node_ns} if node_ns else {})))}]
        }
        eda.update_cr(
            schema=api_stateconfig.STATECONFIG_SCHEMA,
            name=cr_obj.metadata.name,
            spec=state_config_spec)

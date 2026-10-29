#!/usr/bin/env python3
# script to handle BridgeDomain cr
import eda_common as eda
from services.intents.common.utils import EdaUtils
from services.intents.bridgedomain.init import validate
from utils.log import log_msg
from services.intents.common.imports import bridgedomainstate as bds
from services.intents.common.imports import bridgedomain as api_bridgedomain


def process_cr(cr):
    log_msg('BridgeDomain CR:', dict=cr)
    cr_obj = api_bridgedomain.BridgeDomain.from_input(cr)
    validate(cr_obj)
    # config for bridgeDomain will be generated during bridgeDomainDeployment CR processing.
    bd_allocations = {}
    if cr_obj.spec.type != api_bridgedomain.ENUM_BRIDGEDOMAINSPEC_TYPE_SIMPLE:
        bd_allocations = EdaUtils.get_bridge_domain_allocations(bd_cr_obj=cr_obj)
    # create bridgedomainstate CR.
    bd_allocations[api_bridgedomain.constants.Y_CONFIGUREDNAME] = cr_obj.spec.configured_name if cr_obj.spec.configured_name else cr_obj.metadata.name
    eda.update_cr(
        schema=bds.BRIDGEDOMAINSTATE_SCHEMA,
        name=cr_obj.metadata.name,
        spec=bd_allocations,
        labels=cr_obj.metadata.labels)

#!/usr/bin/env python3
# script to handle Router cr
import eda_common as eda
import utils.exceptions as e
from routing.intents.common.utils import is_only_spaces
from services.intents.common.utils import EdaUtils
from services.intents.router.init import validate
from utils.log import log_msg

from services.intents.common.imports import (
    router as api_router,
    routerstate as api_routerstate,
)


def _nonempty_policy_list(policies):
    if policies is None or len(policies) == 0:
        return False
    for p in policies:
        if is_only_spaces(p) is False:
            return True
    return False


def validate_per_afi_policies_require_enabled_afis(bgp):
    for label, af in (('ipv4Unicast', bgp.ipv4_unicast), ('ipv6Unicast', bgp.ipv6_unicast)):
        if af is None:
            continue
        has_pol = _nonempty_policy_list(af.import_policies) or _nonempty_policy_list(af.export_policies)
        if has_pol and not af.enabled:
            raise e.InvalidInput(
                f'spec.bgp.{label} importPolicies/exportPolicies require spec.bgp.{label}.enabled to be true')


def process_cr(cr):
    log_msg('Router CR:', dict=cr)
    cr_obj = api_router.Router.from_input(cr)
    validate(cr_obj)
    if cr_obj.spec.bgp and cr_obj.spec.bgp.enabled:
        validate_per_afi_policies_require_enabled_afis(cr_obj.spec.bgp)
    rtr_allocations = {}
    if cr_obj.spec.type != api_router.ENUM_ROUTERSPEC_TYPE_SIMPLE:
        rtr_allocations = EdaUtils.get_router_allocations(rtr_cr_obj=cr_obj)
    rtr_allocations[api_router.constants.Y_CONFIGUREDNAME] = cr_obj.spec.configured_name if cr_obj.spec.configured_name else cr_obj.metadata.name
    eda.update_cr(
        schema=api_routerstate.ROUTERSTATE_SCHEMA,
        name=cr_obj.metadata.name,
        spec=rtr_allocations,
        labels=cr_obj.metadata.labels)

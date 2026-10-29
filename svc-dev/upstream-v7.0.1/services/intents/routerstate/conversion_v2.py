#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.routerstate as v1alpha1_routerstate
import services.api.v1.pysrc.routerstate as v1_routerstate
import services.api.v2.pysrc.routerstate as v2_routerstate


def convert_from_routerstate_v1alpha1_to_v2(input):
    log_msg('Converting RouterState from v1alpha1 to v2:', dict=input)
    cr = v1alpha1_routerstate.RouterState.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_routerstate.ROUTERSTATE_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )


def convert_from_routerstate_v1_to_v2(input):
    log_msg('Converting RouterState from v1 to v2:', dict=input)
    cr = v1_routerstate.RouterState.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_routerstate.ROUTERSTATE_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )

#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.stateconfig as v1alpha1_stateconfig
import services.api.v1.pysrc.stateconfig as v1_stateconfig
import services.api.v2.pysrc.stateconfig as v2_stateconfig


def convert_from_stateconfig_v1alpha1_to_v2(input):
    log_msg('Converting StateConfig from v1alpha1 to v2:', dict=input)
    cr = v1alpha1_stateconfig.StateConfig.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_stateconfig.STATECONFIG_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )


def convert_from_stateconfig_v1_to_v2(input):
    log_msg('Converting StateConfig from v1 to v2:', dict=input)
    cr = v1_stateconfig.StateConfig.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_stateconfig.STATECONFIG_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )

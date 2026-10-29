#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.stateconfig as v1alpha1_stateconfig
import services.api.v1.pysrc.stateconfig as v1_stateconfig


def convert_from_stateconfig_v1alpha1(input):
    log_msg('Converting StateConfig from v1alpha1 to v1:', dict=input)
    cr = v1alpha1_stateconfig.StateConfig.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v1_stateconfig.STATECONFIG_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )

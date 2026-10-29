#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.edgeping as v1alpha1_edgeping
import services.api.v1.pysrc.edgeping as v1_edgeping
import services.api.v2.pysrc.edgeping as v2_edgeping


def convert_from_edgeping_v1alpha1_to_v2(input):
    log_msg('Converting EdgePing from v1alpha1 to v2:', dict=input)
    cr = v1alpha1_edgeping.EdgePing.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_edgeping.EDGEPING_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )


def convert_from_edgeping_v1_to_v2(input):
    log_msg('Converting EdgePing from v1 to v2:', dict=input)
    cr = v1_edgeping.EdgePing.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_edgeping.EDGEPING_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )

#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.bridgedomain as v1alpha1_bridgedomain
import services.api.v1.pysrc.bridgedomain as v1_bridgedomain


def convert_from_bridgedomain_v1alpha1(input):
    log_msg('Converting BridgeDomain from v1alpha1 to v1:', dict=input)
    cr = v1alpha1_bridgedomain.BridgeDomain.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v1_bridgedomain.BRIDGEDOMAIN_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        ns=cr.metadata.namespace,
        annotations=cr.metadata.annotations,
        spec=cr.spec.to_input()
    )

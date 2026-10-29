#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1alpha1.pysrc.bridgedomaindeployment as v1alpha1_bridgedomaindeployment
import services.api.v1.pysrc.bridgedomaindeployment as v1_bridgedomaindeployment


def convert_from_bridgedomaindeployment_v1alpha1(input):
    log_msg('Converting BridgeDomainDeployment from v1alpha1 to v1:', dict=input)
    cr = v1alpha1_bridgedomaindeployment.BridgeDomainDeployment.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v1_bridgedomaindeployment.BRIDGEDOMAINDEPLOYMENT_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        ns=cr.metadata.namespace,
        annotations=cr.metadata.annotations,
        spec=cr.spec.to_input()
    )

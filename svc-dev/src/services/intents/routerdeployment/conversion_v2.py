#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda
import services.api.v1alpha1.pysrc.routerdeployment as v1alpha1_routerdeployment
import services.api.v1.pysrc.routerdeployment as v1_routerdeployment
import services.api.v2.pysrc.routerdeployment as v2_routerdeployment


def convert_from_routerdeployment_v1alpha1_to_v2(input):
    log_msg('Converting RouterDeployment from v1alpha1 to v2:', dict=input)
    cr = v1alpha1_routerdeployment.RouterDeployment.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_routerdeployment.ROUTERDEPLOYMENT_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )


def convert_from_routerdeployment_v1_to_v2(input):
    log_msg('Converting RouterDeployment from v1 to v2:', dict=input)
    cr = v1_routerdeployment.RouterDeployment.from_input(input)
    # do any conversion required here, followed by recreating the cr in the new version
    eda.update_cr(
        schema=v2_routerdeployment.ROUTERDEPLOYMENT_SCHEMA,
        name=cr.metadata.name,
        labels=cr.metadata.labels,
        annotations=cr.metadata.annotations,
        ns=cr.metadata.namespace,
        spec=cr.spec.to_input()
    )

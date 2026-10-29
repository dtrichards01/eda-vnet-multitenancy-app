#!/usr/bin/env python3

from utils.log import log_msg
import eda_common as eda

import services.api.v1.pysrc.bridgedomaindeployment as v1_bdd
import services.api.v2.pysrc.bridgedomaindeployment as v2_bdd


def convert_bridgedomaindeployment_spec_from_v1_to_v2(v1_spec_obj: v1_bdd.BridgeDomainDeploymentSpec):
    v1_as_v2_spec = v1_spec_obj.to_input()
    v1_type = v1_as_v2_spec.get(v1_bdd.Y_TYPE)
    if v1_type == v1_bdd.ENUM_BRIDGEDOMAINDEPLOYMENTSPECTYPE_SIMPLE:
        v1_as_v2_spec[v2_bdd.constants.Y_TYPE] = v2_bdd.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_SIMPLE
    elif v1_type == v1_bdd.ENUM_BRIDGEDOMAINDEPLOYMENTSPECTYPE_DEFAULT:
        v1_as_v2_spec[v2_bdd.constants.Y_TYPE] = v2_bdd.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_DEFAULT
    return v1_as_v2_spec


def _convert_to_v2(v1_spec_obj: v1_bdd.BridgeDomainDeploymentSpec, metadata: v1_bdd.Metadata):
    v2_spec = convert_bridgedomaindeployment_spec_from_v1_to_v2(v1_spec_obj=v1_spec_obj)
    eda.update_cr(
        schema=v2_bdd.BRIDGEDOMAINDEPLOYMENT_SCHEMA,
        name=metadata.name,
        labels=metadata.labels,
        annotations=metadata.annotations,
        ns=metadata.namespace,
        spec=v2_spec
    )


def convert_from_bridgedomaindeployment_v1alpha1_to_v2(input):
    log_msg('Converting BridgeDomainDeployment from v1alpha1 to v2:', dict=input)
    v1_cr_obj = v1_bdd.BridgeDomainDeployment.from_input(input)
    _convert_to_v2(v1_spec_obj=v1_cr_obj.spec, metadata=v1_cr_obj.metadata)


def convert_from_bridgedomaindeployment_v1_to_v2(input):
    log_msg('Converting BridgeDomainDeployment from v1 to v2:', dict=input)
    v1_cr_obj = v1_bdd.BridgeDomainDeployment.from_input(input)
    _convert_to_v2(v1_spec_obj=v1_cr_obj.spec, metadata=v1_cr_obj.metadata)

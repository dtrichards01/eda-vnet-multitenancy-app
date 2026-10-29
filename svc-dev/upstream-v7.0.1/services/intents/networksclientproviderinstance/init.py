#!/usr/bin/env python3
import eda_common as eda
import eda_config as ecfg

from services.api.v2.pysrc.networksclientproviderinstance import NetworksClientProviderInstance

_NCPI_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v2', kind='NetworksClientProviderInstance')


def validate(cr: NetworksClientProviderInstance):
    """Validate the given NetworksClientProviderInstance CR."""
    if not cr.spec.namespace:
        raise ValueError(
            f"NetworksClientProviderInstance '{cr.metadata.name}': spec.namespace must be set"
        )
    _validate_single_instance(cr)


def _validate_single_instance(cr: NetworksClientProviderInstance):
    """Reject a second NetworksClientProviderInstance with the same spec.namespace."""
    existing = ecfg.list_crs(schema=_NCPI_SCHEMA, filter=[])
    for existing_cr in existing:
        existing_name = existing_cr.get('metadata', {}).get('name', '')
        existing_spec_ns = existing_cr.get('spec', {}).get('namespace', '')
        if existing_spec_ns == cr.spec.namespace and existing_name and existing_name != cr.metadata.name:
            raise ValueError(
                f"NetworksClientProviderInstance '{cr.metadata.name}': another instance "
                f"'{existing_name}' already monitors namespace '{cr.spec.namespace}'; "
                f"only one instance per spec.namespace is allowed"
            )

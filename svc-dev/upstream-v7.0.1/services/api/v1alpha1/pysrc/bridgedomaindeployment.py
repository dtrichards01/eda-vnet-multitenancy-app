#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_BRIDGEDOMAINDEPLOYMENTSPECTYPE_SIMPLE = 'SIMPLE'
ENUM_BRIDGEDOMAINDEPLOYMENTSPECTYPE_DEFAULT = 'DEFAULT'
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_NODE = 'node'
Y_TYPE = 'type'
# Package objects (GVK Schemas)
BRIDGEDOMAINDEPLOYMENT_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='BridgeDomainDeployment')


class BridgeDomainDeploymentSpec:
    def __init__(
        self,
        bridgeDomain: str,
        node: str,
        type: str,
    ):
        self.bridgeDomain = bridgeDomain
        self.node = node
        self.type = type

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.type is not None:
            _rval[Y_TYPE] = self.type
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainDeploymentSpec | None':
        if obj:
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _node = obj.get(Y_NODE)
            _type = obj.get(Y_TYPE, "DEFAULT")
            return BridgeDomainDeploymentSpec(
                bridgeDomain=_bridgeDomain,
                node=_node,
                type=_type,
            )
        return None  # pragma: no cover


class BridgeDomainDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainDeploymentStatus | None':
        if obj:
            return BridgeDomainDeploymentStatus(
            )
        return None  # pragma: no cover


class BridgeDomainDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BridgeDomainDeploymentSpec | None = None,
        status: BridgeDomainDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BRIDGEDOMAINDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BridgeDomainDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = BridgeDomainDeploymentStatus.from_input(obj.get(Y_STATUS))
            return BridgeDomainDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BridgeDomainDeploymentList:
    def __init__(
        self,
        items: list[BridgeDomainDeployment],
        listMeta: object | None = None
    ):
        self.items = items
        self.listMeta = listMeta

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.items is not None:
            _rval[Y_ITEMS] = self.items
        if self.listMeta is not None:
            _rval[Y_METADATA] = self.listMeta
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BridgeDomainDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

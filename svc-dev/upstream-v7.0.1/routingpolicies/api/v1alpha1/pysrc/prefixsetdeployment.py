#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_NODE = 'node'
Y_PREFIXSET = 'prefixSet'
# Package objects (GVK Schemas)
PREFIXSETDEPLOYMENT_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='PrefixSetDeployment')


class PrefixSetDeploymentSpec:
    def __init__(
        self,
        node: str,
        prefixSet: str | None = None,
    ):
        self.node = node
        self.prefixSet = prefixSet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.prefixSet is not None:
            _rval[Y_PREFIXSET] = self.prefixSet
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixSetDeploymentSpec | None':
        if obj:
            _node = obj.get(Y_NODE)
            _prefixSet = obj.get(Y_PREFIXSET)
            return PrefixSetDeploymentSpec(
                node=_node,
                prefixSet=_prefixSet,
            )
        return None  # pragma: no cover


class PrefixSetDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixSetDeploymentStatus | None':
        if obj:
            return PrefixSetDeploymentStatus(
            )
        return None  # pragma: no cover


class PrefixSetDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: PrefixSetDeploymentSpec | None = None,
        status: PrefixSetDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = PREFIXSETDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixSetDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = PrefixSetDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = PrefixSetDeploymentStatus.from_input(obj.get(Y_STATUS))
            return PrefixSetDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class PrefixSetDeploymentList:
    def __init__(
        self,
        items: list[PrefixSetDeployment],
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
    def from_input(obj) -> 'PrefixSetDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return PrefixSetDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_NODE = 'node'
Y_ASPATHSET = 'asPathSet'
# Package objects (GVK Schemas)
ASPATHSETDEPLOYMENT_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='ASPathSetDeployment')


class ASPathSetDeploymentSpec:
    def __init__(
        self,
        node: str,
        asPathSet: str | None = None,
    ):
        self.node = node
        self.asPathSet = asPathSet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.asPathSet is not None:
            _rval[Y_ASPATHSET] = self.asPathSet
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathSetDeploymentSpec | None':
        if obj:
            _node = obj.get(Y_NODE)
            _asPathSet = obj.get(Y_ASPATHSET)
            return ASPathSetDeploymentSpec(
                node=_node,
                asPathSet=_asPathSet,
            )
        return None  # pragma: no cover


class ASPathSetDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathSetDeploymentStatus | None':
        if obj:
            return ASPathSetDeploymentStatus(
            )
        return None  # pragma: no cover


class ASPathSetDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: ASPathSetDeploymentSpec | None = None,
        status: ASPathSetDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ASPATHSETDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'ASPathSetDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = ASPathSetDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = ASPathSetDeploymentStatus.from_input(obj.get(Y_STATUS))
            return ASPathSetDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class ASPathSetDeploymentList:
    def __init__(
        self,
        items: list[ASPathSetDeployment],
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
    def from_input(obj) -> 'ASPathSetDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return ASPathSetDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

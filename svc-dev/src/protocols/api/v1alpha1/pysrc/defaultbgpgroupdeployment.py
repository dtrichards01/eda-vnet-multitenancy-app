#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_DEFAULTBGPGROUP = 'defaultBGPGroup'
Y_NODE = 'node'
# Package objects (GVK Schemas)
DEFAULTBGPGROUPDEPLOYMENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='DefaultBGPGroupDeployment')


class DefaultBGPGroupDeploymentSpec:
    def __init__(
        self,
        defaultBGPGroup: str,
        node: str,
    ):
        self.defaultBGPGroup = defaultBGPGroup
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.defaultBGPGroup is not None:
            _rval[Y_DEFAULTBGPGROUP] = self.defaultBGPGroup
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPGroupDeploymentSpec | None':
        if obj:
            _defaultBGPGroup = obj.get(Y_DEFAULTBGPGROUP)
            _node = obj.get(Y_NODE)
            return DefaultBGPGroupDeploymentSpec(
                defaultBGPGroup=_defaultBGPGroup,
                node=_node,
            )
        return None  # pragma: no cover


class DefaultBGPGroupDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPGroupDeploymentStatus | None':
        if obj:
            return DefaultBGPGroupDeploymentStatus(
            )
        return None  # pragma: no cover


class DefaultBGPGroupDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultBGPGroupDeploymentSpec | None = None,
        status: DefaultBGPGroupDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTBGPGROUPDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPGroupDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultBGPGroupDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultBGPGroupDeploymentStatus.from_input(obj.get(Y_STATUS))
            return DefaultBGPGroupDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultBGPGroupDeploymentList:
    def __init__(
        self,
        items: list[DefaultBGPGroupDeployment],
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
    def from_input(obj) -> 'DefaultBGPGroupDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultBGPGroupDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

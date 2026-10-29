#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_DEFAULTOSPFAREA = 'defaultOSPFArea'
Y_DEFAULTOSPFINSTANCE = 'defaultOSPFInstance'
Y_DEFAULTROUTER = 'defaultRouter'
Y_NODE = 'node'
# Package objects (GVK Schemas)
DEFAULTOSPFAREADEPLOYMENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='DefaultOSPFAreaDeployment')


class DefaultOSPFAreaDeploymentSpec:
    def __init__(
        self,
        defaultOSPFArea: str,
        defaultOSPFInstance: str,
        defaultRouter: str,
        node: str,
    ):
        self.defaultOSPFArea = defaultOSPFArea
        self.defaultOSPFInstance = defaultOSPFInstance
        self.defaultRouter = defaultRouter
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.defaultOSPFArea is not None:
            _rval[Y_DEFAULTOSPFAREA] = self.defaultOSPFArea
        if self.defaultOSPFInstance is not None:
            _rval[Y_DEFAULTOSPFINSTANCE] = self.defaultOSPFInstance
        if self.defaultRouter is not None:
            _rval[Y_DEFAULTROUTER] = self.defaultRouter
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFAreaDeploymentSpec | None':
        if obj:
            _defaultOSPFArea = obj.get(Y_DEFAULTOSPFAREA)
            _defaultOSPFInstance = obj.get(Y_DEFAULTOSPFINSTANCE)
            _defaultRouter = obj.get(Y_DEFAULTROUTER)
            _node = obj.get(Y_NODE)
            return DefaultOSPFAreaDeploymentSpec(
                defaultOSPFArea=_defaultOSPFArea,
                defaultOSPFInstance=_defaultOSPFInstance,
                defaultRouter=_defaultRouter,
                node=_node,
            )
        return None  # pragma: no cover


class DefaultOSPFAreaDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFAreaDeploymentStatus | None':
        if obj:
            return DefaultOSPFAreaDeploymentStatus(
            )
        return None  # pragma: no cover


class DefaultOSPFAreaDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultOSPFAreaDeploymentSpec | None = None,
        status: DefaultOSPFAreaDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTOSPFAREADEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFAreaDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultOSPFAreaDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultOSPFAreaDeploymentStatus.from_input(obj.get(Y_STATUS))
            return DefaultOSPFAreaDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultOSPFAreaDeploymentList:
    def __init__(
        self,
        items: list[DefaultOSPFAreaDeployment],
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
    def from_input(obj) -> 'DefaultOSPFAreaDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultOSPFAreaDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

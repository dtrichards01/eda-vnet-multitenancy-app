#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_DEFAULTOSPFINSTANCE = 'defaultOSPFInstance'
Y_DEFAULTROUTER = 'defaultRouter'
Y_NODE = 'node'
# Package objects (GVK Schemas)
DEFAULTOSPFINSTANCEDEPLOYMENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='DefaultOSPFInstanceDeployment')


class DefaultOSPFInstanceDeploymentSpec:
    def __init__(
        self,
        defaultOSPFInstance: str,
        defaultRouter: str,
        node: str,
    ):
        self.defaultOSPFInstance = defaultOSPFInstance
        self.defaultRouter = defaultRouter
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.defaultOSPFInstance is not None:
            _rval[Y_DEFAULTOSPFINSTANCE] = self.defaultOSPFInstance
        if self.defaultRouter is not None:
            _rval[Y_DEFAULTROUTER] = self.defaultRouter
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInstanceDeploymentSpec | None':
        if obj:
            _defaultOSPFInstance = obj.get(Y_DEFAULTOSPFINSTANCE)
            _defaultRouter = obj.get(Y_DEFAULTROUTER)
            _node = obj.get(Y_NODE)
            return DefaultOSPFInstanceDeploymentSpec(
                defaultOSPFInstance=_defaultOSPFInstance,
                defaultRouter=_defaultRouter,
                node=_node,
            )
        return None  # pragma: no cover


class DefaultOSPFInstanceDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInstanceDeploymentStatus | None':
        if obj:
            return DefaultOSPFInstanceDeploymentStatus(
            )
        return None  # pragma: no cover


class DefaultOSPFInstanceDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: DefaultOSPFInstanceDeploymentSpec | None = None,
        status: DefaultOSPFInstanceDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = DEFAULTOSPFINSTANCEDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultOSPFInstanceDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = DefaultOSPFInstanceDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = DefaultOSPFInstanceDeploymentStatus.from_input(obj.get(Y_STATUS))
            return DefaultOSPFInstanceDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class DefaultOSPFInstanceDeploymentList:
    def __init__(
        self,
        items: list[DefaultOSPFInstanceDeployment],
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
    def from_input(obj) -> 'DefaultOSPFInstanceDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return DefaultOSPFInstanceDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_OSPFAREA = 'ospfArea'
Y_OSPFINSTANCE = 'ospfInstance'
Y_ROUTER = 'router'
Y_NODE = 'node'
# Package objects (GVK Schemas)
OSPFAREADEPLOYMENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='OSPFAreaDeployment')


class OSPFAreaDeploymentSpec:
    def __init__(
        self,
        ospfArea: str,
        ospfInstance: str,
        router: str,
        node: str,
    ):
        self.ospfArea = ospfArea
        self.ospfInstance = ospfInstance
        self.router = router
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.ospfArea is not None:
            _rval[Y_OSPFAREA] = self.ospfArea
        if self.ospfInstance is not None:
            _rval[Y_OSPFINSTANCE] = self.ospfInstance
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaDeploymentSpec | None':
        if obj:
            _ospfArea = obj.get(Y_OSPFAREA)
            _ospfInstance = obj.get(Y_OSPFINSTANCE)
            _router = obj.get(Y_ROUTER)
            _node = obj.get(Y_NODE)
            return OSPFAreaDeploymentSpec(
                ospfArea=_ospfArea,
                ospfInstance=_ospfInstance,
                router=_router,
                node=_node,
            )
        return None  # pragma: no cover


class OSPFAreaDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaDeploymentStatus | None':
        if obj:
            return OSPFAreaDeploymentStatus(
            )
        return None  # pragma: no cover


class OSPFAreaDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: OSPFAreaDeploymentSpec | None = None,
        status: OSPFAreaDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = OSPFAREADEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFAreaDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = OSPFAreaDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = OSPFAreaDeploymentStatus.from_input(obj.get(Y_STATUS))
            return OSPFAreaDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class OSPFAreaDeploymentList:
    def __init__(
        self,
        items: list[OSPFAreaDeployment],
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
    def from_input(obj) -> 'OSPFAreaDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return OSPFAreaDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

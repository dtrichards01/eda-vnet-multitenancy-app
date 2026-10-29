#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_OSPFINSTANCE = 'ospfInstance'
Y_ROUTER = 'router'
Y_NODE = 'node'
# Package objects (GVK Schemas)
OSPFINSTANCEDEPLOYMENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='OSPFInstanceDeployment')


class OSPFInstanceDeploymentSpec:
    def __init__(
        self,
        ospfInstance: str,
        router: str,
        node: str,
    ):
        self.ospfInstance = ospfInstance
        self.router = router
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.ospfInstance is not None:
            _rval[Y_OSPFINSTANCE] = self.ospfInstance
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceDeploymentSpec | None':
        if obj:
            _ospfInstance = obj.get(Y_OSPFINSTANCE)
            _router = obj.get(Y_ROUTER)
            _node = obj.get(Y_NODE)
            return OSPFInstanceDeploymentSpec(
                ospfInstance=_ospfInstance,
                router=_router,
                node=_node,
            )
        return None  # pragma: no cover


class OSPFInstanceDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceDeploymentStatus | None':
        if obj:
            return OSPFInstanceDeploymentStatus(
            )
        return None  # pragma: no cover


class OSPFInstanceDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: OSPFInstanceDeploymentSpec | None = None,
        status: OSPFInstanceDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = OSPFINSTANCEDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = OSPFInstanceDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = OSPFInstanceDeploymentStatus.from_input(obj.get(Y_STATUS))
            return OSPFInstanceDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class OSPFInstanceDeploymentList:
    def __init__(
        self,
        items: list[OSPFInstanceDeployment],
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
    def from_input(obj) -> 'OSPFInstanceDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return OSPFInstanceDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

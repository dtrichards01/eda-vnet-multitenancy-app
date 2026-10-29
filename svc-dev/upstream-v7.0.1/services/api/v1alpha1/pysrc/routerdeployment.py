#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_ROUTER = 'router'
Y_NODE = 'node'
# Package objects (GVK Schemas)
ROUTERDEPLOYMENT_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='RouterDeployment')


class RouterDeploymentSpec:
    def __init__(
        self,
        router: str,
        node: str,
    ):
        self.router = router
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouterDeploymentSpec | None':
        if obj:
            _router = obj.get(Y_ROUTER)
            _node = obj.get(Y_NODE)
            return RouterDeploymentSpec(
                router=_router,
                node=_node,
            )
        return None  # pragma: no cover


class RouterDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouterDeploymentStatus | None':
        if obj:
            return RouterDeploymentStatus(
            )
        return None  # pragma: no cover


class RouterDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: RouterDeploymentSpec | None = None,
        status: RouterDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ROUTERDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'RouterDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = RouterDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = RouterDeploymentStatus.from_input(obj.get(Y_STATUS))
            return RouterDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class RouterDeploymentList:
    def __init__(
        self,
        items: list[RouterDeployment],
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
    def from_input(obj) -> 'RouterDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return RouterDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

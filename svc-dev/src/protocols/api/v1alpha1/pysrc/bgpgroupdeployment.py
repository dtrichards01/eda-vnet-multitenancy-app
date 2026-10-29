#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_BGPGROUP = 'bgpGroup'
Y_NODE = 'node'
Y_ROUTER = 'router'
# Package objects (GVK Schemas)
BGPGROUPDEPLOYMENT_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='BGPGroupDeployment')


class BGPGroupDeploymentSpec:
    def __init__(
        self,
        bgpGroup: str,
        node: str,
        router: str,
    ):
        self.bgpGroup = bgpGroup
        self.node = node
        self.router = router

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bgpGroup is not None:
            _rval[Y_BGPGROUP] = self.bgpGroup
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupDeploymentSpec | None':
        if obj:
            _bgpGroup = obj.get(Y_BGPGROUP)
            _node = obj.get(Y_NODE)
            _router = obj.get(Y_ROUTER)
            return BGPGroupDeploymentSpec(
                bgpGroup=_bgpGroup,
                node=_node,
                router=_router,
            )
        return None  # pragma: no cover


class BGPGroupDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupDeploymentStatus | None':
        if obj:
            return BGPGroupDeploymentStatus(
            )
        return None  # pragma: no cover


class BGPGroupDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BGPGroupDeploymentSpec | None = None,
        status: BGPGroupDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BGPGROUPDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BGPGroupDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = BGPGroupDeploymentStatus.from_input(obj.get(Y_STATUS))
            return BGPGroupDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BGPGroupDeploymentList:
    def __init__(
        self,
        items: list[BGPGroupDeployment],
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
    def from_input(obj) -> 'BGPGroupDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BGPGroupDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

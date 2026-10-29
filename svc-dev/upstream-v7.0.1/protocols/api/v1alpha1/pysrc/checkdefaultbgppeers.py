#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_NODESELECTOR = 'nodeSelector'
Y_NODES = 'nodes'
Y_WAITFOR = 'waitFor'
Y_ID = 'id'
Y_RESULT = 'result'
# Package objects (GVK Schemas)
CHECKDEFAULTBGPPEERS_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1alpha1', kind='CheckDefaultBgpPeers')


class CheckDefaultBgpPeersSpec:
    def __init__(
        self,
        waitFor: int,
        nodeSelector: list[str] | None = None,
        nodes: list[str] | None = None,
    ):
        self.waitFor = waitFor
        self.nodeSelector = nodeSelector
        self.nodes = nodes

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.waitFor is not None:
            _rval[Y_WAITFOR] = self.waitFor
        if self.nodeSelector is not None:
            _rval[Y_NODESELECTOR] = self.nodeSelector
        if self.nodes is not None:
            _rval[Y_NODES] = self.nodes
        return _rval

    @staticmethod
    def from_input(obj) -> 'CheckDefaultBgpPeersSpec | None':
        if obj:
            _waitFor = obj.get(Y_WAITFOR)
            _nodeSelector = obj.get(Y_NODESELECTOR)
            _nodes = obj.get(Y_NODES)
            return CheckDefaultBgpPeersSpec(
                waitFor=_waitFor,
                nodeSelector=_nodeSelector,
                nodes=_nodes,
            )
        return None  # pragma: no cover


class CheckDefaultBgpPeersStatus:
    def __init__(
        self,
        result: str,
        id: int | None = None,
    ):
        self.result = result
        self.id = id

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.result is not None:
            _rval[Y_RESULT] = self.result
        if self.id is not None:
            _rval[Y_ID] = self.id
        return _rval

    @staticmethod
    def from_input(obj) -> 'CheckDefaultBgpPeersStatus | None':
        if obj:
            _result = obj.get(Y_RESULT)
            _id = obj.get(Y_ID)
            return CheckDefaultBgpPeersStatus(
                result=_result,
                id=_id,
            )
        return None  # pragma: no cover


class CheckDefaultBgpPeers:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: CheckDefaultBgpPeersSpec | None = None,
        status: CheckDefaultBgpPeersStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = CHECKDEFAULTBGPPEERS_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'CheckDefaultBgpPeers | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = CheckDefaultBgpPeersSpec.from_input(obj.get(Y_SPEC, None))
            _status = CheckDefaultBgpPeersStatus.from_input(obj.get(Y_STATUS))
            return CheckDefaultBgpPeers(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class CheckDefaultBgpPeersList:
    def __init__(
        self,
        items: list[CheckDefaultBgpPeers],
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
    def from_input(obj) -> 'CheckDefaultBgpPeersList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return CheckDefaultBgpPeersList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_NODE = 'node'
Y_COMMUNITYSET = 'communitySet'
# Package objects (GVK Schemas)
COMMUNITYSETDEPLOYMENT_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='CommunitySetDeployment')


class CommunitySetDeploymentSpec:
    def __init__(
        self,
        node: str,
        communitySet: str | None = None,
    ):
        self.node = node
        self.communitySet = communitySet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.communitySet is not None:
            _rval[Y_COMMUNITYSET] = self.communitySet
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySetDeploymentSpec | None':
        if obj:
            _node = obj.get(Y_NODE)
            _communitySet = obj.get(Y_COMMUNITYSET)
            return CommunitySetDeploymentSpec(
                node=_node,
                communitySet=_communitySet,
            )
        return None  # pragma: no cover


class CommunitySetDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySetDeploymentStatus | None':
        if obj:
            return CommunitySetDeploymentStatus(
            )
        return None  # pragma: no cover


class CommunitySetDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: CommunitySetDeploymentSpec | None = None,
        status: CommunitySetDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = COMMUNITYSETDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'CommunitySetDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = CommunitySetDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = CommunitySetDeploymentStatus.from_input(obj.get(Y_STATUS))
            return CommunitySetDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class CommunitySetDeploymentList:
    def __init__(
        self,
        items: list[CommunitySetDeployment],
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
    def from_input(obj) -> 'CommunitySetDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return CommunitySetDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

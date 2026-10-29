#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_NODE = 'node'
Y_TAGSET = 'tagSet'
# Package objects (GVK Schemas)
TAGSETDEPLOYMENT_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='TagSetDeployment')


class TagSetDeploymentSpec:
    def __init__(
        self,
        node: str,
        tagSet: str | None = None,
    ):
        self.node = node
        self.tagSet = tagSet

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.tagSet is not None:
            _rval[Y_TAGSET] = self.tagSet
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagSetDeploymentSpec | None':
        if obj:
            _node = obj.get(Y_NODE)
            _tagSet = obj.get(Y_TAGSET)
            return TagSetDeploymentSpec(
                node=_node,
                tagSet=_tagSet,
            )
        return None  # pragma: no cover


class TagSetDeploymentStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagSetDeploymentStatus | None':
        if obj:
            return TagSetDeploymentStatus(
            )
        return None  # pragma: no cover


class TagSetDeployment:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: TagSetDeploymentSpec | None = None,
        status: TagSetDeploymentStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = TAGSETDEPLOYMENT_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagSetDeployment | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = TagSetDeploymentSpec.from_input(obj.get(Y_SPEC, None))
            _status = TagSetDeploymentStatus.from_input(obj.get(Y_STATUS))
            return TagSetDeployment(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class TagSetDeploymentList:
    def __init__(
        self,
        items: list[TagSetDeployment],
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
    def from_input(obj) -> 'TagSetDeploymentList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return TagSetDeploymentList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_TAG = 'tag'
Y_TAGS = 'tags'
# Package objects (GVK Schemas)
TAGSET_SCHEMA = eda.Schema(group='routingpolicies.eda.nokia.com', version='v1alpha1', kind='TagSet')


class Tag:
    def __init__(
        self,
        tag: int,
    ):
        self.tag = tag

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.tag is not None:
            _rval[Y_TAG] = self.tag
        return _rval

    @staticmethod
    def from_input(obj) -> 'Tag | None':
        if obj:
            _tag = obj.get(Y_TAG)
            return Tag(
                tag=_tag,
            )
        return None  # pragma: no cover


class TagSetSpec:
    def __init__(
        self,
        tags: list[Tag],
    ):
        self.tags = tags

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.tags is not None:
            _rval[Y_TAGS] = [x.to_input() for x in self.tags]
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagSetSpec | None':
        if obj:
            _tags = []
            if obj.get(Y_TAGS) is not None:
                for x in obj.get(Y_TAGS):
                    _tags.append(Tag.from_input(x))
            return TagSetSpec(
                tags=_tags,
            )
        return None  # pragma: no cover


class TagSetStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagSetStatus | None':
        if obj:
            return TagSetStatus(
            )
        return None  # pragma: no cover


class TagSet:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: TagSetSpec | None = None,
        status: TagSetStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = TAGSET_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'TagSet | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = TagSetSpec.from_input(obj.get(Y_SPEC, None))
            _status = TagSetStatus.from_input(obj.get(Y_STATUS))
            return TagSet(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class TagSetList:
    def __init__(
        self,
        items: list[TagSet],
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
    def from_input(obj) -> 'TagSetList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return TagSetList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

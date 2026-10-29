#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_ENABLED = 'enabled'
Y_DEFAULTOSPFINSTANCE = 'defaultOSPFInstance'
Y_VERSION = 'version'
Y_ADDRESSFAMILY = 'addressFamily'
# Package objects (GVK Schemas)
OSPFINSTANCESTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='OSPFInstanceState')


class OSPFInstanceStateSpec:
    def __init__(
        self,
        enabled: bool,
        defaultOSPFInstance: bool,
        version: str | None = None,
        addressFamily: str | None = None,
    ):
        self.enabled = enabled
        self.defaultOSPFInstance = defaultOSPFInstance
        self.version = version
        self.addressFamily = addressFamily

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.defaultOSPFInstance is not None:
            _rval[Y_DEFAULTOSPFINSTANCE] = self.defaultOSPFInstance
        if self.version is not None:
            _rval[Y_VERSION] = self.version
        if self.addressFamily is not None:
            _rval[Y_ADDRESSFAMILY] = self.addressFamily
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceStateSpec | None':
        if obj:
            _enabled = obj.get(Y_ENABLED)
            _defaultOSPFInstance = obj.get(Y_DEFAULTOSPFINSTANCE)
            _version = obj.get(Y_VERSION)
            _addressFamily = obj.get(Y_ADDRESSFAMILY)
            return OSPFInstanceStateSpec(
                enabled=_enabled,
                defaultOSPFInstance=_defaultOSPFInstance,
                version=_version,
                addressFamily=_addressFamily,
            )
        return None  # pragma: no cover


class OSPFInstanceStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceStateStatus | None':
        if obj:
            return OSPFInstanceStateStatus(
            )
        return None  # pragma: no cover


class OSPFInstanceState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: OSPFInstanceStateSpec | None = None,
        status: OSPFInstanceStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = OSPFINSTANCESTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInstanceState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = OSPFInstanceStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = OSPFInstanceStateStatus.from_input(obj.get(Y_STATUS))
            return OSPFInstanceState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class OSPFInstanceStateList:
    def __init__(
        self,
        items: list[OSPFInstanceState],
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
    def from_input(obj) -> 'OSPFInstanceStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return OSPFInstanceStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

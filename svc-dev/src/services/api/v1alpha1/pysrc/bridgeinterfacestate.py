#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .vlanstate import SubInterface
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_SUBINTERFACES = 'subInterfaces'
# Package objects (GVK Schemas)
BRIDGEINTERFACESTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='BridgeInterfaceState')


class BridgeInterfaceStateSpec:
    def __init__(
        self,
        bridgeDomain: str,
        subInterfaces: list[SubInterface],
    ):
        self.bridgeDomain = bridgeDomain
        self.subInterfaces = subInterfaces

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.subInterfaces is not None:
            _rval[Y_SUBINTERFACES] = [x.to_input() for x in self.subInterfaces]
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterfaceStateSpec | None':
        if obj:
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _subInterfaces = []
            if obj.get(Y_SUBINTERFACES) is not None:
                for x in obj.get(Y_SUBINTERFACES):
                    _subInterfaces.append(SubInterface.from_input(x))
            return BridgeInterfaceStateSpec(
                bridgeDomain=_bridgeDomain,
                subInterfaces=_subInterfaces,
            )
        return None  # pragma: no cover


class BridgeInterfaceStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterfaceStateStatus | None':
        if obj:
            return BridgeInterfaceStateStatus(
            )
        return None  # pragma: no cover


class BridgeInterfaceState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BridgeInterfaceStateSpec | None = None,
        status: BridgeInterfaceStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BRIDGEINTERFACESTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterfaceState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BridgeInterfaceStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = BridgeInterfaceStateStatus.from_input(obj.get(Y_STATUS))
            return BridgeInterfaceState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BridgeInterfaceStateList:
    def __init__(
        self,
        items: list[BridgeInterfaceState],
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
    def from_input(obj) -> 'BridgeInterfaceStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BridgeInterfaceStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

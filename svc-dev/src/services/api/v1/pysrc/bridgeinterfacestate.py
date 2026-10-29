#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .vlanstate import SubInterface
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_BRIDGEDOMAINCONFIGUREDNAME = 'bridgeDomainConfiguredName'
Y_SUBINTERFACES = 'subInterfaces'
Y_UPLINKS = 'uplinks'
# Package objects (GVK Schemas)
BRIDGEINTERFACESTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='BridgeInterfaceState')


class BridgeInterfaceStateSpec:
    def __init__(
        self,
        bridgeDomain: str,
        bridgeDomainConfiguredName: str,
        subInterfaces: list[SubInterface],
        uplinks: list[SubInterface] | None = None,
    ):
        self.bridgeDomain = bridgeDomain
        self.bridgeDomainConfiguredName = bridgeDomainConfiguredName
        self.subInterfaces = subInterfaces
        self.uplinks = uplinks

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.bridgeDomainConfiguredName is not None:
            _rval[Y_BRIDGEDOMAINCONFIGUREDNAME] = self.bridgeDomainConfiguredName
        if self.subInterfaces is not None:
            _rval[Y_SUBINTERFACES] = [x.to_input() for x in self.subInterfaces]
        if self.uplinks is not None:
            _rval[Y_UPLINKS] = [x.to_input() for x in self.uplinks]
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterfaceStateSpec | None':
        if obj:
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _bridgeDomainConfiguredName = obj.get(Y_BRIDGEDOMAINCONFIGUREDNAME)
            _subInterfaces = []
            if obj.get(Y_SUBINTERFACES) is not None:
                for x in obj.get(Y_SUBINTERFACES):
                    _subInterfaces.append(SubInterface.from_input(x))
            _uplinks = []
            if obj.get(Y_UPLINKS) is not None:
                for x in obj.get(Y_UPLINKS):
                    _uplinks.append(SubInterface.from_input(x))
            return BridgeInterfaceStateSpec(
                bridgeDomain=_bridgeDomain,
                bridgeDomainConfiguredName=_bridgeDomainConfiguredName,
                subInterfaces=_subInterfaces,
                uplinks=_uplinks,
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

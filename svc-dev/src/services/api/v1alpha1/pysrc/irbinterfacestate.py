#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .irbinterface import InterfaceInfo
Y_ROUTER = 'router'
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_INTERFACES = 'interfaces'
# Package objects (GVK Schemas)
IRBINTERFACESTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='IRBInterfaceState')


class IRBInterfaceStateSpec:
    def __init__(
        self,
        router: str,
        bridgeDomain: str,
        interfaces: list[InterfaceInfo] | None = None,
    ):
        self.router = router
        self.bridgeDomain = bridgeDomain
        self.interfaces = interfaces

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.interfaces is not None:
            _rval[Y_INTERFACES] = [x.to_input() for x in self.interfaces]
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBInterfaceStateSpec | None':
        if obj:
            _router = obj.get(Y_ROUTER)
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _interfaces = []
            if obj.get(Y_INTERFACES) is not None:
                for x in obj.get(Y_INTERFACES):
                    _interfaces.append(InterfaceInfo.from_input(x))
            return IRBInterfaceStateSpec(
                router=_router,
                bridgeDomain=_bridgeDomain,
                interfaces=_interfaces,
            )
        return None  # pragma: no cover


class IRBInterfaceStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBInterfaceStateStatus | None':
        if obj:
            return IRBInterfaceStateStatus(
            )
        return None  # pragma: no cover


class IRBInterfaceState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: IRBInterfaceStateSpec | None = None,
        status: IRBInterfaceStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = IRBINTERFACESTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IRBInterfaceState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = IRBInterfaceStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = IRBInterfaceStateStatus.from_input(obj.get(Y_STATUS))
            return IRBInterfaceState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class IRBInterfaceStateList:
    def __init__(
        self,
        items: list[IRBInterfaceState],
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
    def from_input(obj) -> 'IRBInterfaceStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return IRBInterfaceStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

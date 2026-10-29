#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_EDGEPINGSPECPINGTYPE_GATEWAY = 'gateway'
ENUM_EDGEPINGSPECPINGTYPE_EDGEMESH = 'edgemesh'
ENUM_EDGEPINGSPECPINGTYPE_EDGE = 'edge'
Y_PINGTYPE = 'pingType'
Y_VIRTUALNETWORK = 'virtualNetwork'
Y_DESTINATION = 'destination'
Y_VLANID = 'vlanID'
Y_INTERFACERESOURCE = 'interfaceResource'
Y_ID = 'id'
Y_RESULT = 'result'
# Package objects (GVK Schemas)
EDGEPING_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1alpha1', kind='EdgePing')


class EdgePingSpec:
    def __init__(
        self,
        pingType: str,
        virtualNetwork: str,
        destination: str,
        vlanID: int,
        interfaceResource: str,
    ):
        self.pingType = pingType
        self.virtualNetwork = virtualNetwork
        self.destination = destination
        self.vlanID = vlanID
        self.interfaceResource = interfaceResource

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.pingType is not None:
            _rval[Y_PINGTYPE] = self.pingType
        if self.virtualNetwork is not None:
            _rval[Y_VIRTUALNETWORK] = self.virtualNetwork
        if self.destination is not None:
            _rval[Y_DESTINATION] = self.destination
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
        if self.interfaceResource is not None:
            _rval[Y_INTERFACERESOURCE] = self.interfaceResource
        return _rval

    @staticmethod
    def from_input(obj) -> 'EdgePingSpec | None':
        if obj:
            _pingType = obj.get(Y_PINGTYPE)
            _virtualNetwork = obj.get(Y_VIRTUALNETWORK)
            _destination = obj.get(Y_DESTINATION)
            _vlanID = obj.get(Y_VLANID)
            _interfaceResource = obj.get(Y_INTERFACERESOURCE)
            return EdgePingSpec(
                pingType=_pingType,
                virtualNetwork=_virtualNetwork,
                destination=_destination,
                vlanID=_vlanID,
                interfaceResource=_interfaceResource,
            )
        return None  # pragma: no cover


class EdgePingStatus:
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
    def from_input(obj) -> 'EdgePingStatus | None':
        if obj:
            _result = obj.get(Y_RESULT)
            _id = obj.get(Y_ID)
            return EdgePingStatus(
                result=_result,
                id=_id,
            )
        return None  # pragma: no cover


class EdgePing:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: EdgePingSpec | None = None,
        status: EdgePingStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = EDGEPING_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'EdgePing | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = EdgePingSpec.from_input(obj.get(Y_SPEC, None))
            _status = EdgePingStatus.from_input(obj.get(Y_STATUS))
            return EdgePing(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class EdgePingList:
    def __init__(
        self,
        items: list[EdgePing],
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
    def from_input(obj) -> 'EdgePingList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return EdgePingList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_VLANID = 'vlanID'
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_BRIDGEDOMAINCONFIGUREDNAME = 'bridgeDomainConfiguredName'
Y_SUBINTERFACES = 'subInterfaces'
Y_UPLINKS = 'uplinks'
Y_NODEINTERFACE = 'nodeInterface'
Y_NODESUBINTERFACE = 'nodeSubInterface'
Y_INTERFACE = 'interface'
Y_INTERFACERESOURCE = 'interfaceResource'
Y_NODE = 'node'
Y_OPERATINGSYSTEM = 'operatingSystem'
Y_SUBINTERFACEINDEX = 'subInterfaceIndex'
# Package objects (GVK Schemas)
VLANSTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='VLANState')


class SubInterface:
    def __init__(
        self,
        nodeInterface: str,
        interface: str,
        interfaceResource: str,
        node: str,
        nodeSubInterface: str | None = None,
        operatingSystem: str | None = None,
        vlanID: str | None = None,
        subInterfaceIndex: int | None = None,
    ):
        self.nodeInterface = nodeInterface
        self.interface = interface
        self.interfaceResource = interfaceResource
        self.node = node
        self.nodeSubInterface = nodeSubInterface
        self.operatingSystem = operatingSystem
        self.vlanID = vlanID
        self.subInterfaceIndex = subInterfaceIndex

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.nodeInterface is not None:
            _rval[Y_NODEINTERFACE] = self.nodeInterface
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.interfaceResource is not None:
            _rval[Y_INTERFACERESOURCE] = self.interfaceResource
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.nodeSubInterface is not None:
            _rval[Y_NODESUBINTERFACE] = self.nodeSubInterface
        if self.operatingSystem is not None:
            _rval[Y_OPERATINGSYSTEM] = self.operatingSystem
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
        if self.subInterfaceIndex is not None:
            _rval[Y_SUBINTERFACEINDEX] = self.subInterfaceIndex
        return _rval

    @staticmethod
    def from_input(obj) -> 'SubInterface | None':
        if obj:
            _nodeInterface = obj.get(Y_NODEINTERFACE)
            _interface = obj.get(Y_INTERFACE)
            _interfaceResource = obj.get(Y_INTERFACERESOURCE)
            _node = obj.get(Y_NODE)
            _nodeSubInterface = obj.get(Y_NODESUBINTERFACE)
            _operatingSystem = obj.get(Y_OPERATINGSYSTEM)
            _vlanID = obj.get(Y_VLANID)
            _subInterfaceIndex = obj.get(Y_SUBINTERFACEINDEX)
            return SubInterface(
                nodeInterface=_nodeInterface,
                interface=_interface,
                interfaceResource=_interfaceResource,
                node=_node,
                nodeSubInterface=_nodeSubInterface,
                operatingSystem=_operatingSystem,
                vlanID=_vlanID,
                subInterfaceIndex=_subInterfaceIndex,
            )
        return None  # pragma: no cover


class VLANStateSpec:
    def __init__(
        self,
        vlanID: str,
        bridgeDomain: str,
        bridgeDomainConfiguredName: str,
        subInterfaces: list[SubInterface],
        uplinks: list[SubInterface] | None = None,
    ):
        self.vlanID = vlanID
        self.bridgeDomain = bridgeDomain
        self.bridgeDomainConfiguredName = bridgeDomainConfiguredName
        self.subInterfaces = subInterfaces
        self.uplinks = uplinks

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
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
    def from_input(obj) -> 'VLANStateSpec | None':
        if obj:
            _vlanID = obj.get(Y_VLANID)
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
            return VLANStateSpec(
                vlanID=_vlanID,
                bridgeDomain=_bridgeDomain,
                bridgeDomainConfiguredName=_bridgeDomainConfiguredName,
                subInterfaces=_subInterfaces,
                uplinks=_uplinks,
            )
        return None  # pragma: no cover


class VLANStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'VLANStateStatus | None':
        if obj:
            return VLANStateStatus(
            )
        return None  # pragma: no cover


class VLANState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: VLANStateSpec | None = None,
        status: VLANStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = VLANSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VLANState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = VLANStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = VLANStateStatus.from_input(obj.get(Y_STATUS))
            return VLANState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class VLANStateList:
    def __init__(
        self,
        items: list[VLANState],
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
    def from_input(obj) -> 'VLANStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return VLANStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

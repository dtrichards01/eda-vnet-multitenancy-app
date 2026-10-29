#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_INSTANCE = 'instance'
Y_INSTANCEENABLED = 'instanceEnabled'
Y_NODEINTERFACE = 'nodeInterface'
Y_NODEINTERFACENAME = 'nodeInterfaceName'
Y_INTERFACE = 'interface'
Y_PASSIVE = 'passive'
Y_AREA = 'area'
Y_AREAID = 'areaId'
Y_DEFAULTOSPFINTERFACE = 'defaultOSPFInterface'
Y_NODE = 'node'
Y_OPERATINGSYSTEM = 'operatingSystem'
Y_NETWORKINSTANCENAME = 'networkInstanceName'
Y_ROUTER = 'router'
Y_ROUTERCONFIGUREDNAME = 'routerConfiguredName'
Y_VERSION = 'version'
Y_ADDRESSFAMILY = 'addressFamily'
# Package objects (GVK Schemas)
OSPFINTERFACESTATE_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='OSPFInterfaceState')


class OSPFInterfaceStateSpec:
    def __init__(
        self,
        instance: str,
        instanceEnabled: bool,
        area: str,
        areaId: str,
        defaultOSPFInterface: bool,
        nodeInterface: str | None = None,
        nodeInterfaceName: str | None = None,
        interface: str | None = None,
        passive: bool | None = None,
        node: str | None = None,
        operatingSystem: str | None = None,
        networkInstanceName: str | None = None,
        router: str | None = None,
        routerConfiguredName: str | None = None,
        version: str | None = None,
        addressFamily: str | None = None,
    ):
        self.instance = instance
        self.instanceEnabled = instanceEnabled
        self.area = area
        self.areaId = areaId
        self.defaultOSPFInterface = defaultOSPFInterface
        self.nodeInterface = nodeInterface
        self.nodeInterfaceName = nodeInterfaceName
        self.interface = interface
        self.passive = passive
        self.node = node
        self.operatingSystem = operatingSystem
        self.networkInstanceName = networkInstanceName
        self.router = router
        self.routerConfiguredName = routerConfiguredName
        self.version = version
        self.addressFamily = addressFamily

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.instance is not None:
            _rval[Y_INSTANCE] = self.instance
        if self.instanceEnabled is not None:
            _rval[Y_INSTANCEENABLED] = self.instanceEnabled
        if self.area is not None:
            _rval[Y_AREA] = self.area
        if self.areaId is not None:
            _rval[Y_AREAID] = self.areaId
        if self.defaultOSPFInterface is not None:
            _rval[Y_DEFAULTOSPFINTERFACE] = self.defaultOSPFInterface
        if self.nodeInterface is not None:
            _rval[Y_NODEINTERFACE] = self.nodeInterface
        if self.nodeInterfaceName is not None:
            _rval[Y_NODEINTERFACENAME] = self.nodeInterfaceName
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.passive is not None:
            _rval[Y_PASSIVE] = self.passive
        if self.node is not None:
            _rval[Y_NODE] = self.node
        if self.operatingSystem is not None:
            _rval[Y_OPERATINGSYSTEM] = self.operatingSystem
        if self.networkInstanceName is not None:
            _rval[Y_NETWORKINSTANCENAME] = self.networkInstanceName
        if self.router is not None:
            _rval[Y_ROUTER] = self.router
        if self.routerConfiguredName is not None:
            _rval[Y_ROUTERCONFIGUREDNAME] = self.routerConfiguredName
        if self.version is not None:
            _rval[Y_VERSION] = self.version
        if self.addressFamily is not None:
            _rval[Y_ADDRESSFAMILY] = self.addressFamily
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInterfaceStateSpec | None':
        if obj:
            _instance = obj.get(Y_INSTANCE)
            _instanceEnabled = obj.get(Y_INSTANCEENABLED)
            _area = obj.get(Y_AREA)
            _areaId = obj.get(Y_AREAID)
            _defaultOSPFInterface = obj.get(Y_DEFAULTOSPFINTERFACE)
            _nodeInterface = obj.get(Y_NODEINTERFACE)
            _nodeInterfaceName = obj.get(Y_NODEINTERFACENAME)
            _interface = obj.get(Y_INTERFACE)
            _passive = obj.get(Y_PASSIVE)
            _node = obj.get(Y_NODE)
            _operatingSystem = obj.get(Y_OPERATINGSYSTEM)
            _networkInstanceName = obj.get(Y_NETWORKINSTANCENAME)
            _router = obj.get(Y_ROUTER)
            _routerConfiguredName = obj.get(Y_ROUTERCONFIGUREDNAME)
            _version = obj.get(Y_VERSION)
            _addressFamily = obj.get(Y_ADDRESSFAMILY)
            return OSPFInterfaceStateSpec(
                instance=_instance,
                instanceEnabled=_instanceEnabled,
                area=_area,
                areaId=_areaId,
                defaultOSPFInterface=_defaultOSPFInterface,
                nodeInterface=_nodeInterface,
                nodeInterfaceName=_nodeInterfaceName,
                interface=_interface,
                passive=_passive,
                node=_node,
                operatingSystem=_operatingSystem,
                networkInstanceName=_networkInstanceName,
                router=_router,
                routerConfiguredName=_routerConfiguredName,
                version=_version,
                addressFamily=_addressFamily,
            )
        return None  # pragma: no cover


class OSPFInterfaceStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInterfaceStateStatus | None':
        if obj:
            return OSPFInterfaceStateStatus(
            )
        return None  # pragma: no cover


class OSPFInterfaceState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: OSPFInterfaceStateSpec | None = None,
        status: OSPFInterfaceStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = OSPFINTERFACESTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'OSPFInterfaceState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = OSPFInterfaceStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = OSPFInterfaceStateStatus.from_input(obj.get(Y_STATUS))
            return OSPFInterfaceState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class OSPFInterfaceStateList:
    def __init__(
        self,
        items: list[OSPFInterfaceState],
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
    def from_input(obj) -> 'OSPFInterfaceStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return OSPFInterfaceStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

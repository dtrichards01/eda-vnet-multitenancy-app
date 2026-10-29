#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .servicescommon import Egress, Ingress

ENUM_VLANSPECMACDUPLICATIONDETECTIONACTION_BLACKHOLE = 'Blackhole'
ENUM_VLANSPECMACDUPLICATIONDETECTIONACTION_OPERDOWN = 'OperDown'
ENUM_VLANSPECMACDUPLICATIONDETECTIONACTION_STOPLEARNING = 'StopLearning'
ENUM_VLANSPECMACDUPLICATIONDETECTIONACTION_USEBRIDGEDOMAINACTION = 'UseBridgeDomainAction'
Y_DESCRIPTION = 'description'
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_INTERFACESELECTOR = 'interfaceSelector'
Y_VLANID = 'vlanID'
Y_VLANPOOL = 'vlanPool'
Y_UPLINK = 'uplink'
Y_INGRESS = 'ingress'
Y_EGRESS = 'egress'
Y_MACDUPLICATIONDETECTIONACTION = 'macDuplicationDetectionAction'
Y_L2MTU = 'l2MTU'
Y_SPLITHORIZONGROUP = 'splitHorizonGroup'
Y_UPLINKSELECTOR = 'uplinkSelector'
Y_UPLINKVLANPOOL = 'uplinkVLANPool'
Y_UPLINKVLANID = 'uplinkVLANID'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_NUMSUBINTERFACES = 'numSubInterfaces'
Y_NUMSUBINTERFACESOPERDOWN = 'numSubInterfacesOperDown'
Y_SUBINTERFACES = 'subInterfaces'
Y_UPLINKS = 'uplinks'
Y_ENABLED = 'enabled'
Y_NODEINTERFACE = 'nodeInterface'
Y_INTERFACE = 'interface'
Y_INTERFACERESOURCE = 'interfaceResource'
Y_NODE = 'node'
Y_OPERATINGSYSTEM = 'operatingSystem'
Y_SUBINTERFACEINDEX = 'subInterfaceIndex'
# Package objects (GVK Schemas)
VLAN_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='VLAN')


class SubInterfaceStatus:
    def __init__(
        self,
        nodeInterface: str,
        interface: str,
        interfaceResource: str,
        node: str,
        enabled: bool | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        operatingSystem: str | None = None,
        vlanID: str | None = None,
        subInterfaceIndex: int | None = None,
    ):
        self.nodeInterface = nodeInterface
        self.interface = interface
        self.interfaceResource = interfaceResource
        self.node = node
        self.enabled = enabled
        self.operationalState = operationalState
        self.lastChange = lastChange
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
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.operationalState is not None:
            _rval[Y_OPERATIONALSTATE] = self.operationalState
        if self.lastChange is not None:
            _rval[Y_LASTCHANGE] = self.lastChange
        if self.operatingSystem is not None:
            _rval[Y_OPERATINGSYSTEM] = self.operatingSystem
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
        if self.subInterfaceIndex is not None:
            _rval[Y_SUBINTERFACEINDEX] = self.subInterfaceIndex
        return _rval

    @staticmethod
    def from_input(obj) -> 'SubInterfaceStatus | None':
        if obj:
            _nodeInterface = obj.get(Y_NODEINTERFACE)
            _interface = obj.get(Y_INTERFACE)
            _interfaceResource = obj.get(Y_INTERFACERESOURCE)
            _node = obj.get(Y_NODE)
            _enabled = obj.get(Y_ENABLED)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _operatingSystem = obj.get(Y_OPERATINGSYSTEM)
            _vlanID = obj.get(Y_VLANID)
            _subInterfaceIndex = obj.get(Y_SUBINTERFACEINDEX)
            return SubInterfaceStatus(
                nodeInterface=_nodeInterface,
                interface=_interface,
                interfaceResource=_interfaceResource,
                node=_node,
                enabled=_enabled,
                operationalState=_operationalState,
                lastChange=_lastChange,
                operatingSystem=_operatingSystem,
                vlanID=_vlanID,
                subInterfaceIndex=_subInterfaceIndex,
            )
        return None  # pragma: no cover


class Uplink:
    def __init__(
        self,
        uplinkSelector: list[str] | None = None,
        uplinkVLANPool: str | None = None,
        uplinkVLANID: str | None = None,
        ingress: Ingress | None = None,
        egress: Egress | None = None,
    ):
        self.uplinkSelector = uplinkSelector
        self.uplinkVLANPool = uplinkVLANPool
        self.uplinkVLANID = uplinkVLANID
        self.ingress = ingress
        self.egress = egress

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.uplinkSelector is not None:
            _rval[Y_UPLINKSELECTOR] = self.uplinkSelector
        if self.uplinkVLANPool is not None:
            _rval[Y_UPLINKVLANPOOL] = self.uplinkVLANPool
        if self.uplinkVLANID is not None:
            _rval[Y_UPLINKVLANID] = self.uplinkVLANID
        if self.ingress is not None:
            _rval[Y_INGRESS] = self.ingress.to_input()
        if self.egress is not None:
            _rval[Y_EGRESS] = self.egress.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Uplink | None':
        if obj:
            _uplinkSelector = obj.get(Y_UPLINKSELECTOR)
            _uplinkVLANPool = obj.get(Y_UPLINKVLANPOOL)
            _uplinkVLANID = obj.get(Y_UPLINKVLANID, "pool")
            _ingress = Ingress.from_input(obj.get(Y_INGRESS))
            _egress = Egress.from_input(obj.get(Y_EGRESS))
            return Uplink(
                uplinkSelector=_uplinkSelector,
                uplinkVLANPool=_uplinkVLANPool,
                uplinkVLANID=_uplinkVLANID,
                ingress=_ingress,
                egress=_egress,
            )
        return None  # pragma: no cover


class VLANSpec:
    def __init__(
        self,
        bridgeDomain: str,
        interfaceSelector: list[str],
        description: str | None = None,
        vlanID: str | None = None,
        vlanPool: str | None = None,
        uplink: Uplink | None = None,
        ingress: Ingress | None = None,
        egress: Egress | None = None,
        macDuplicationDetectionAction: str | None = None,
        l2MTU: int | None = None,
        splitHorizonGroup: str | None = None,
    ):
        self.bridgeDomain = bridgeDomain
        self.interfaceSelector = interfaceSelector
        self.description = description
        self.vlanID = vlanID
        self.vlanPool = vlanPool
        self.uplink = uplink
        self.ingress = ingress
        self.egress = egress
        self.macDuplicationDetectionAction = macDuplicationDetectionAction
        self.l2MTU = l2MTU
        self.splitHorizonGroup = splitHorizonGroup

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.interfaceSelector is not None:
            _rval[Y_INTERFACESELECTOR] = self.interfaceSelector
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
        if self.vlanPool is not None:
            _rval[Y_VLANPOOL] = self.vlanPool
        if self.uplink is not None:
            _rval[Y_UPLINK] = self.uplink.to_input()
        if self.ingress is not None:
            _rval[Y_INGRESS] = self.ingress.to_input()
        if self.egress is not None:
            _rval[Y_EGRESS] = self.egress.to_input()
        if self.macDuplicationDetectionAction is not None:
            _rval[Y_MACDUPLICATIONDETECTIONACTION] = self.macDuplicationDetectionAction
        if self.l2MTU is not None:
            _rval[Y_L2MTU] = self.l2MTU
        if self.splitHorizonGroup is not None:
            _rval[Y_SPLITHORIZONGROUP] = self.splitHorizonGroup
        return _rval

    @staticmethod
    def from_input(obj) -> 'VLANSpec | None':
        if obj:
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _interfaceSelector = obj.get(Y_INTERFACESELECTOR)
            _description = obj.get(Y_DESCRIPTION)
            _vlanID = obj.get(Y_VLANID, "pool")
            _vlanPool = obj.get(Y_VLANPOOL)
            _uplink = Uplink.from_input(obj.get(Y_UPLINK))
            _ingress = Ingress.from_input(obj.get(Y_INGRESS))
            _egress = Egress.from_input(obj.get(Y_EGRESS))
            _macDuplicationDetectionAction = obj.get(Y_MACDUPLICATIONDETECTIONACTION)
            _l2MTU = obj.get(Y_L2MTU)
            _splitHorizonGroup = obj.get(Y_SPLITHORIZONGROUP)
            return VLANSpec(
                bridgeDomain=_bridgeDomain,
                interfaceSelector=_interfaceSelector,
                description=_description,
                vlanID=_vlanID,
                vlanPool=_vlanPool,
                uplink=_uplink,
                ingress=_ingress,
                egress=_egress,
                macDuplicationDetectionAction=_macDuplicationDetectionAction,
                l2MTU=_l2MTU,
                splitHorizonGroup=_splitHorizonGroup,
            )
        return None  # pragma: no cover


class VLANStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        numSubInterfaces: int | None = None,
        numSubInterfacesOperDown: int | None = None,
        subInterfaces: list[SubInterfaceStatus] | None = None,
        uplinks: list[SubInterfaceStatus] | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.numSubInterfaces = numSubInterfaces
        self.numSubInterfacesOperDown = numSubInterfacesOperDown
        self.subInterfaces = subInterfaces
        self.uplinks = uplinks

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.health is not None:
            _rval[Y_HEALTH] = self.health
        if self.healthScoreReason is not None:
            _rval[Y_HEALTHSCOREREASON] = self.healthScoreReason
        if self.operationalState is not None:
            _rval[Y_OPERATIONALSTATE] = self.operationalState
        if self.lastChange is not None:
            _rval[Y_LASTCHANGE] = self.lastChange
        if self.numSubInterfaces is not None:
            _rval[Y_NUMSUBINTERFACES] = self.numSubInterfaces
        if self.numSubInterfacesOperDown is not None:
            _rval[Y_NUMSUBINTERFACESOPERDOWN] = self.numSubInterfacesOperDown
        if self.subInterfaces is not None:
            _rval[Y_SUBINTERFACES] = [x.to_input() for x in self.subInterfaces]
        if self.uplinks is not None:
            _rval[Y_UPLINKS] = [x.to_input() for x in self.uplinks]
        return _rval

    @staticmethod
    def from_input(obj) -> 'VLANStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _numSubInterfaces = obj.get(Y_NUMSUBINTERFACES)
            _numSubInterfacesOperDown = obj.get(Y_NUMSUBINTERFACESOPERDOWN)
            _subInterfaces = []
            if obj.get(Y_SUBINTERFACES) is not None:
                for x in obj.get(Y_SUBINTERFACES):
                    _subInterfaces.append(SubInterfaceStatus.from_input(x))
            _uplinks = []
            if obj.get(Y_UPLINKS) is not None:
                for x in obj.get(Y_UPLINKS):
                    _uplinks.append(SubInterfaceStatus.from_input(x))
            return VLANStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                numSubInterfaces=_numSubInterfaces,
                numSubInterfacesOperDown=_numSubInterfacesOperDown,
                subInterfaces=_subInterfaces,
                uplinks=_uplinks,
            )
        return None  # pragma: no cover


class VLAN:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: VLANSpec | None = None,
        status: VLANStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = VLAN_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'VLAN | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = VLANSpec.from_input(obj.get(Y_SPEC, None))
            _status = VLANStatus.from_input(obj.get(Y_STATUS))
            return VLAN(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class VLANList:
    def __init__(
        self,
        items: list[VLAN],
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
    def from_input(obj) -> 'VLANList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return VLANList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .servicescommon import Egress, Ingress
from .vlan import SubInterfaceStatus, Uplink

ENUM_BRIDGEINTERFACESPECMACDUPLICATIONDETECTIONACTION_BLACKHOLE = 'Blackhole'
ENUM_BRIDGEINTERFACESPECMACDUPLICATIONDETECTIONACTION_OPERDOWN = 'OperDown'
ENUM_BRIDGEINTERFACESPECMACDUPLICATIONDETECTIONACTION_STOPLEARNING = 'StopLearning'
ENUM_BRIDGEINTERFACESPECMACDUPLICATIONDETECTIONACTION_USEBRIDGEDOMAINACTION = 'UseBridgeDomainAction'
Y_BRIDGEDOMAIN = 'bridgeDomain'
Y_DESCRIPTION = 'description'
Y_VLANID = 'vlanID'
Y_UPLINK = 'uplink'
Y_INTERFACE = 'interface'
Y_MACDUPLICATIONDETECTIONACTION = 'macDuplicationDetectionAction'
Y_INGRESS = 'ingress'
Y_EGRESS = 'egress'
Y_L2MTU = 'l2MTU'
Y_SPLITHORIZONGROUP = 'splitHorizonGroup'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_SUBINTERFACES = 'subInterfaces'
Y_UPLINKS = 'uplinks'
# Package objects (GVK Schemas)
BRIDGEINTERFACE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='BridgeInterface')


class BridgeInterfaceSpec:
    def __init__(
        self,
        bridgeDomain: str,
        vlanID: str,
        interface: str,
        description: str | None = None,
        uplink: Uplink | None = None,
        macDuplicationDetectionAction: str | None = None,
        ingress: Ingress | None = None,
        egress: Egress | None = None,
        l2MTU: int | None = None,
        splitHorizonGroup: str | None = None,
    ):
        self.bridgeDomain = bridgeDomain
        self.vlanID = vlanID
        self.interface = interface
        self.description = description
        self.uplink = uplink
        self.macDuplicationDetectionAction = macDuplicationDetectionAction
        self.ingress = ingress
        self.egress = egress
        self.l2MTU = l2MTU
        self.splitHorizonGroup = splitHorizonGroup

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.bridgeDomain is not None:
            _rval[Y_BRIDGEDOMAIN] = self.bridgeDomain
        if self.vlanID is not None:
            _rval[Y_VLANID] = self.vlanID
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.uplink is not None:
            _rval[Y_UPLINK] = self.uplink.to_input()
        if self.macDuplicationDetectionAction is not None:
            _rval[Y_MACDUPLICATIONDETECTIONACTION] = self.macDuplicationDetectionAction
        if self.ingress is not None:
            _rval[Y_INGRESS] = self.ingress.to_input()
        if self.egress is not None:
            _rval[Y_EGRESS] = self.egress.to_input()
        if self.l2MTU is not None:
            _rval[Y_L2MTU] = self.l2MTU
        if self.splitHorizonGroup is not None:
            _rval[Y_SPLITHORIZONGROUP] = self.splitHorizonGroup
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterfaceSpec | None':
        if obj:
            _bridgeDomain = obj.get(Y_BRIDGEDOMAIN)
            _vlanID = obj.get(Y_VLANID)
            _interface = obj.get(Y_INTERFACE)
            _description = obj.get(Y_DESCRIPTION)
            _uplink = Uplink.from_input(obj.get(Y_UPLINK))
            _macDuplicationDetectionAction = obj.get(Y_MACDUPLICATIONDETECTIONACTION)
            _ingress = Ingress.from_input(obj.get(Y_INGRESS))
            _egress = Egress.from_input(obj.get(Y_EGRESS))
            _l2MTU = obj.get(Y_L2MTU)
            _splitHorizonGroup = obj.get(Y_SPLITHORIZONGROUP)
            return BridgeInterfaceSpec(
                bridgeDomain=_bridgeDomain,
                vlanID=_vlanID,
                interface=_interface,
                description=_description,
                uplink=_uplink,
                macDuplicationDetectionAction=_macDuplicationDetectionAction,
                ingress=_ingress,
                egress=_egress,
                l2MTU=_l2MTU,
                splitHorizonGroup=_splitHorizonGroup,
            )
        return None  # pragma: no cover


class BridgeInterfaceStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        subInterfaces: list[SubInterfaceStatus] | None = None,
        uplinks: list[SubInterfaceStatus] | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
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
        if self.subInterfaces is not None:
            _rval[Y_SUBINTERFACES] = [x.to_input() for x in self.subInterfaces]
        if self.uplinks is not None:
            _rval[Y_UPLINKS] = [x.to_input() for x in self.uplinks]
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterfaceStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _subInterfaces = []
            if obj.get(Y_SUBINTERFACES) is not None:
                for x in obj.get(Y_SUBINTERFACES):
                    _subInterfaces.append(SubInterfaceStatus.from_input(x))
            _uplinks = []
            if obj.get(Y_UPLINKS) is not None:
                for x in obj.get(Y_UPLINKS):
                    _uplinks.append(SubInterfaceStatus.from_input(x))
            return BridgeInterfaceStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                subInterfaces=_subInterfaces,
                uplinks=_uplinks,
            )
        return None  # pragma: no cover


class BridgeInterface:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BridgeInterfaceSpec | None = None,
        status: BridgeInterfaceStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BRIDGEINTERFACE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeInterface | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BridgeInterfaceSpec.from_input(obj.get(Y_SPEC, None))
            _status = BridgeInterfaceStatus.from_input(obj.get(Y_STATUS))
            return BridgeInterface(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BridgeInterfaceList:
    def __init__(
        self,
        items: list[BridgeInterface],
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
    def from_input(obj) -> 'BridgeInterfaceList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BridgeInterfaceList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

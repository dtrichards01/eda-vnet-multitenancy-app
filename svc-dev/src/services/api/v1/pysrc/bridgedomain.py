#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_BRIDGEDOMAINSPECTYPE_SIMPLE = 'SIMPLE'
ENUM_BRIDGEDOMAINSPECTYPE_EVPNVXLAN = 'EVPNVXLAN'

ENUM_MACDUPLICATIONDETECTIONACTION_BLACKHOLE = 'Blackhole'
ENUM_MACDUPLICATIONDETECTIONACTION_OPERDOWN = 'OperDown'
ENUM_MACDUPLICATIONDETECTIONACTION_STOPLEARNING = 'StopLearning'
ENUM_MACDUPLICATIONDETECTIONACTION_ = ''
Y_CONFIGUREDNAME = 'configuredName'
Y_TYPE = 'type'
Y_DESCRIPTION = 'description'
Y_VNI = 'vni'
Y_VNIPOOL = 'vniPool'
Y_EVI = 'evi'
Y_EVIPOOL = 'eviPool'
Y_IMPORTTARGET = 'importTarget'
Y_EXPORTTARGET = 'exportTarget'
Y_TUNNELINDEXPOOL = 'tunnelIndexPool'
Y_MACLIMIT = 'macLimit'
Y_MACAGING = 'macAging'
Y_L2PROXYARPND = 'l2proxyARPND'
Y_MACDUPLICATIONDETECTION = 'macDuplicationDetection'
Y_MACLEARNING = 'macLearning'
Y_ENABLED = 'enabled'
Y_MONITORINGWINDOW = 'monitoringWindow'
Y_HOLDDOWNTIME = 'holdDownTime'
Y_NUMMOVES = 'numMoves'
Y_ACTION = 'action'
Y_PROXYARP = 'proxyARP'
Y_PROXYND = 'proxyND'
Y_DYNAMICLEARNING = 'dynamicLearning'
Y_IPDUPLICATION = 'ipDuplication'
Y_TABLESIZE = 'tableSize'
Y_AGETIME = 'ageTime'
Y_SENDREFRESH = 'sendRefresh'
Y_DESIREDMINTRANSMITINT = 'desiredMinTransmitInt'
Y_REQUIREDMINRECEIVE = 'requiredMinReceive'
Y_DETECTIONMULTIPLIER = 'detectionMultiplier'
Y_MINECHORECEIVEINTERVAL = 'minEchoReceiveInterval'
Y_TTL = 'ttl'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_TUNNELINDEX = 'tunnelIndex'
Y_NUMSUBINTERFACES = 'numSubInterfaces'
Y_NUMSUBINTERFACESOPERDOWN = 'numSubInterfacesOperDown'
Y_NUMNODES = 'numNodes'
Y_NODES = 'nodes'
# Package objects (GVK Schemas)
BRIDGEDOMAIN_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='BridgeDomain')


class BFD:
    def __init__(
        self,
        enabled: bool,
        desiredMinTransmitInt: int | None = None,
        requiredMinReceive: int | None = None,
        detectionMultiplier: int | None = None,
        minEchoReceiveInterval: int | None = None,
        ttl: int | None = None,
    ):
        self.enabled = enabled
        self.desiredMinTransmitInt = desiredMinTransmitInt
        self.requiredMinReceive = requiredMinReceive
        self.detectionMultiplier = detectionMultiplier
        self.minEchoReceiveInterval = minEchoReceiveInterval
        self.ttl = ttl

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.desiredMinTransmitInt is not None:
            _rval[Y_DESIREDMINTRANSMITINT] = self.desiredMinTransmitInt
        if self.requiredMinReceive is not None:
            _rval[Y_REQUIREDMINRECEIVE] = self.requiredMinReceive
        if self.detectionMultiplier is not None:
            _rval[Y_DETECTIONMULTIPLIER] = self.detectionMultiplier
        if self.minEchoReceiveInterval is not None:
            _rval[Y_MINECHORECEIVEINTERVAL] = self.minEchoReceiveInterval
        if self.ttl is not None:
            _rval[Y_TTL] = self.ttl
        return _rval

    @staticmethod
    def from_input(obj) -> 'BFD | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _desiredMinTransmitInt = obj.get(Y_DESIREDMINTRANSMITINT, 1000000)
            _requiredMinReceive = obj.get(Y_REQUIREDMINRECEIVE, 1000000)
            _detectionMultiplier = obj.get(Y_DETECTIONMULTIPLIER, 3)
            _minEchoReceiveInterval = obj.get(Y_MINECHORECEIVEINTERVAL, 0)
            _ttl = obj.get(Y_TTL)
            return BFD(
                enabled=_enabled,
                desiredMinTransmitInt=_desiredMinTransmitInt,
                requiredMinReceive=_requiredMinReceive,
                detectionMultiplier=_detectionMultiplier,
                minEchoReceiveInterval=_minEchoReceiveInterval,
                ttl=_ttl,
            )
        return None  # pragma: no cover


class DynamicLearning:
    def __init__(
        self,
        enabled: bool | None = None,
        ageTime: int | None = None,
        sendRefresh: int | None = None,
    ):
        self.enabled = enabled
        self.ageTime = ageTime
        self.sendRefresh = sendRefresh

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.ageTime is not None:
            _rval[Y_AGETIME] = self.ageTime
        if self.sendRefresh is not None:
            _rval[Y_SENDREFRESH] = self.sendRefresh
        return _rval

    @staticmethod
    def from_input(obj) -> 'DynamicLearning | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _ageTime = obj.get(Y_AGETIME)
            _sendRefresh = obj.get(Y_SENDREFRESH)
            return DynamicLearning(
                enabled=_enabled,
                ageTime=_ageTime,
                sendRefresh=_sendRefresh,
            )
        return None  # pragma: no cover


class IPDuplication:
    def __init__(
        self,
        enabled: bool | None = None,
        monitoringWindow: int | None = None,
        numMoves: int | None = None,
        holdDownTime: int | None = None,
    ):
        self.enabled = enabled
        self.monitoringWindow = monitoringWindow
        self.numMoves = numMoves
        self.holdDownTime = holdDownTime

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.monitoringWindow is not None:
            _rval[Y_MONITORINGWINDOW] = self.monitoringWindow
        if self.numMoves is not None:
            _rval[Y_NUMMOVES] = self.numMoves
        if self.holdDownTime is not None:
            _rval[Y_HOLDDOWNTIME] = self.holdDownTime
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPDuplication | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _monitoringWindow = obj.get(Y_MONITORINGWINDOW, 3)
            _numMoves = obj.get(Y_NUMMOVES, 5)
            _holdDownTime = obj.get(Y_HOLDDOWNTIME, 9)
            return IPDuplication(
                enabled=_enabled,
                monitoringWindow=_monitoringWindow,
                numMoves=_numMoves,
                holdDownTime=_holdDownTime,
            )
        return None  # pragma: no cover


class L2ProxyARPND:
    def __init__(
        self,
        proxyARP: bool | None = None,
        proxyND: bool | None = None,
        dynamicLearning: DynamicLearning | None = None,
        ipDuplication: IPDuplication | None = None,
        tableSize: int | None = None,
    ):
        self.proxyARP = proxyARP
        self.proxyND = proxyND
        self.dynamicLearning = dynamicLearning
        self.ipDuplication = ipDuplication
        self.tableSize = tableSize

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.proxyARP is not None:
            _rval[Y_PROXYARP] = self.proxyARP
        if self.proxyND is not None:
            _rval[Y_PROXYND] = self.proxyND
        if self.dynamicLearning is not None:
            _rval[Y_DYNAMICLEARNING] = self.dynamicLearning.to_input()
        if self.ipDuplication is not None:
            _rval[Y_IPDUPLICATION] = self.ipDuplication.to_input()
        if self.tableSize is not None:
            _rval[Y_TABLESIZE] = self.tableSize
        return _rval

    @staticmethod
    def from_input(obj) -> 'L2ProxyARPND | None':
        if obj:
            _proxyARP = obj.get(Y_PROXYARP, False)
            _proxyND = obj.get(Y_PROXYND, False)
            _dynamicLearning = DynamicLearning.from_input(obj.get(Y_DYNAMICLEARNING))
            _ipDuplication = IPDuplication.from_input(obj.get(Y_IPDUPLICATION))
            _tableSize = obj.get(Y_TABLESIZE, 250)
            return L2ProxyARPND(
                proxyARP=_proxyARP,
                proxyND=_proxyND,
                dynamicLearning=_dynamicLearning,
                ipDuplication=_ipDuplication,
                tableSize=_tableSize,
            )
        return None  # pragma: no cover


class MACDuplicationDetection:
    def __init__(
        self,
        enabled: bool | None = None,
        monitoringWindow: int | None = None,
        holdDownTime: int | None = None,
        numMoves: int | None = None,
        action: str | None = None,
    ):
        self.enabled = enabled
        self.monitoringWindow = monitoringWindow
        self.holdDownTime = holdDownTime
        self.numMoves = numMoves
        self.action = action

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.monitoringWindow is not None:
            _rval[Y_MONITORINGWINDOW] = self.monitoringWindow
        if self.holdDownTime is not None:
            _rval[Y_HOLDDOWNTIME] = self.holdDownTime
        if self.numMoves is not None:
            _rval[Y_NUMMOVES] = self.numMoves
        if self.action is not None:
            _rval[Y_ACTION] = self.action
        return _rval

    @staticmethod
    def from_input(obj) -> 'MACDuplicationDetection | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _monitoringWindow = obj.get(Y_MONITORINGWINDOW, 3)
            _holdDownTime = obj.get(Y_HOLDDOWNTIME, 9)
            _numMoves = obj.get(Y_NUMMOVES, 5)
            _action = obj.get(Y_ACTION, "StopLearning")
            return MACDuplicationDetection(
                enabled=_enabled,
                monitoringWindow=_monitoringWindow,
                holdDownTime=_holdDownTime,
                numMoves=_numMoves,
                action=_action,
            )
        return None  # pragma: no cover


class BridgeDomainSpec:
    def __init__(
        self,
        configuredName: str | None = None,
        type: str | None = None,
        description: str | None = None,
        vni: int | None = None,
        vniPool: str | None = None,
        evi: int | None = None,
        eviPool: str | None = None,
        importTarget: str | None = None,
        exportTarget: str | None = None,
        tunnelIndexPool: str | None = None,
        macLimit: int | None = None,
        macAging: int | None = None,
        l2proxyARPND: L2ProxyARPND | None = None,
        macDuplicationDetection: MACDuplicationDetection | None = None,
        macLearning: bool | None = None,
    ):
        self.configuredName = configuredName
        self.type = type
        self.description = description
        self.vni = vni
        self.vniPool = vniPool
        self.evi = evi
        self.eviPool = eviPool
        self.importTarget = importTarget
        self.exportTarget = exportTarget
        self.tunnelIndexPool = tunnelIndexPool
        self.macLimit = macLimit
        self.macAging = macAging
        self.l2proxyARPND = l2proxyARPND
        self.macDuplicationDetection = macDuplicationDetection
        self.macLearning = macLearning

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        if self.type is not None:
            _rval[Y_TYPE] = self.type
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.vni is not None:
            _rval[Y_VNI] = self.vni
        if self.vniPool is not None:
            _rval[Y_VNIPOOL] = self.vniPool
        if self.evi is not None:
            _rval[Y_EVI] = self.evi
        if self.eviPool is not None:
            _rval[Y_EVIPOOL] = self.eviPool
        if self.importTarget is not None:
            _rval[Y_IMPORTTARGET] = self.importTarget
        if self.exportTarget is not None:
            _rval[Y_EXPORTTARGET] = self.exportTarget
        if self.tunnelIndexPool is not None:
            _rval[Y_TUNNELINDEXPOOL] = self.tunnelIndexPool
        if self.macLimit is not None:
            _rval[Y_MACLIMIT] = self.macLimit
        if self.macAging is not None:
            _rval[Y_MACAGING] = self.macAging
        if self.l2proxyARPND is not None:
            _rval[Y_L2PROXYARPND] = self.l2proxyARPND.to_input()
        if self.macDuplicationDetection is not None:
            _rval[Y_MACDUPLICATIONDETECTION] = self.macDuplicationDetection.to_input()
        if self.macLearning is not None:
            _rval[Y_MACLEARNING] = self.macLearning
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainSpec | None':
        if obj:
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            _type = obj.get(Y_TYPE, "EVPNVXLAN")
            _description = obj.get(Y_DESCRIPTION)
            _vni = obj.get(Y_VNI)
            _vniPool = obj.get(Y_VNIPOOL, "vni-pool")
            _evi = obj.get(Y_EVI)
            _eviPool = obj.get(Y_EVIPOOL, "evi-pool")
            _importTarget = obj.get(Y_IMPORTTARGET)
            _exportTarget = obj.get(Y_EXPORTTARGET)
            _tunnelIndexPool = obj.get(Y_TUNNELINDEXPOOL, "tunnel-index-pool")
            _macLimit = obj.get(Y_MACLIMIT)
            _macAging = obj.get(Y_MACAGING, 300)
            _l2proxyARPND = L2ProxyARPND.from_input(obj.get(Y_L2PROXYARPND))
            _macDuplicationDetection = MACDuplicationDetection.from_input(obj.get(Y_MACDUPLICATIONDETECTION))
            _macLearning = obj.get(Y_MACLEARNING, True)
            return BridgeDomainSpec(
                configuredName=_configuredName,
                type=_type,
                description=_description,
                vni=_vni,
                vniPool=_vniPool,
                evi=_evi,
                eviPool=_eviPool,
                importTarget=_importTarget,
                exportTarget=_exportTarget,
                tunnelIndexPool=_tunnelIndexPool,
                macLimit=_macLimit,
                macAging=_macAging,
                l2proxyARPND=_l2proxyARPND,
                macDuplicationDetection=_macDuplicationDetection,
                macLearning=_macLearning,
            )
        return None  # pragma: no cover


class BridgeDomainStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        vni: int | None = None,
        evi: int | None = None,
        tunnelIndex: int | None = None,
        importTarget: str | None = None,
        exportTarget: str | None = None,
        numSubInterfaces: int | None = None,
        numSubInterfacesOperDown: int | None = None,
        numNodes: int | None = None,
        nodes: list[str] | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.vni = vni
        self.evi = evi
        self.tunnelIndex = tunnelIndex
        self.importTarget = importTarget
        self.exportTarget = exportTarget
        self.numSubInterfaces = numSubInterfaces
        self.numSubInterfacesOperDown = numSubInterfacesOperDown
        self.numNodes = numNodes
        self.nodes = nodes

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
        if self.vni is not None:
            _rval[Y_VNI] = self.vni
        if self.evi is not None:
            _rval[Y_EVI] = self.evi
        if self.tunnelIndex is not None:
            _rval[Y_TUNNELINDEX] = self.tunnelIndex
        if self.importTarget is not None:
            _rval[Y_IMPORTTARGET] = self.importTarget
        if self.exportTarget is not None:
            _rval[Y_EXPORTTARGET] = self.exportTarget
        if self.numSubInterfaces is not None:
            _rval[Y_NUMSUBINTERFACES] = self.numSubInterfaces
        if self.numSubInterfacesOperDown is not None:
            _rval[Y_NUMSUBINTERFACESOPERDOWN] = self.numSubInterfacesOperDown
        if self.numNodes is not None:
            _rval[Y_NUMNODES] = self.numNodes
        if self.nodes is not None:
            _rval[Y_NODES] = self.nodes
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _vni = obj.get(Y_VNI)
            _evi = obj.get(Y_EVI)
            _tunnelIndex = obj.get(Y_TUNNELINDEX)
            _importTarget = obj.get(Y_IMPORTTARGET)
            _exportTarget = obj.get(Y_EXPORTTARGET)
            _numSubInterfaces = obj.get(Y_NUMSUBINTERFACES)
            _numSubInterfacesOperDown = obj.get(Y_NUMSUBINTERFACESOPERDOWN)
            _numNodes = obj.get(Y_NUMNODES)
            _nodes = obj.get(Y_NODES)
            return BridgeDomainStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                vni=_vni,
                evi=_evi,
                tunnelIndex=_tunnelIndex,
                importTarget=_importTarget,
                exportTarget=_exportTarget,
                numSubInterfaces=_numSubInterfaces,
                numSubInterfacesOperDown=_numSubInterfacesOperDown,
                numNodes=_numNodes,
                nodes=_nodes,
            )
        return None  # pragma: no cover


class BridgeDomain:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BridgeDomainSpec | None = None,
        status: BridgeDomainStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BRIDGEDOMAIN_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomain | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BridgeDomainSpec.from_input(obj.get(Y_SPEC, None))
            _status = BridgeDomainStatus.from_input(obj.get(Y_STATUS))
            return BridgeDomain(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BridgeDomainList:
    def __init__(
        self,
        items: list[BridgeDomain],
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
    def from_input(obj) -> 'BridgeDomainList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BridgeDomainList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

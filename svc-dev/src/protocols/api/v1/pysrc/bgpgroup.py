#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
from .bgpcommon import AsPathOptions, IPV4Unicast, IPV6Unicast, LocalAS, PeerAS, SendDefaultRoute, Timers
Y_CONFIGUREDNAME = 'configuredName'
Y_DESCRIPTION = 'description'
Y_IPV4UNICAST = 'ipv4Unicast'
Y_IPV6UNICAST = 'ipv6Unicast'
Y_EXPORTPOLICY = 'exportPolicy'
Y_IMPORTPOLICY = 'importPolicy'
Y_PEERAS = 'peerAS'
Y_LOCALAS = 'localAS'
Y_BFD = 'bfd'
Y_TIMERS = 'timers'
Y_GRSTALEROUTETIME = 'grStaleRouteTime'
Y_SENDCOMMUNITYLARGE = 'sendCommunityLarge'
Y_SENDCOMMUNITYSTANDARD = 'sendCommunityStandard'
Y_ASPATHOPTIONS = 'asPathOptions'
Y_SENDDEFAULTROUTE = 'sendDefaultRoute'
Y_KEYCHAIN = 'keychain'
Y_CLUSTERID = 'clusterID'
Y_LOCALPREFERENCE = 'localPreference'
Y_MULTIHOPMAXHOP = 'multiHopMaxHop'
Y_NEXTHOPSELF = 'nextHopSelf'
Y_CLIENT = 'client'
Y_LOCALADDRESS = 'localAddress'
Y_PASSIVEMODE = 'passiveMode'
Y_TCPMSS = 'tcpMSS'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_NUMPEERS = 'numPeers'
Y_NUMPEERSOPERDOWN = 'numPeersOperDown'
Y_NUMPEERSUNKNOWN = 'numPeersUnknown'
# Package objects (GVK Schemas)
BGPGROUP_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='BGPGroup')


class BGPGroupSpec:
    def __init__(
        self,
        configuredName: str | None = None,
        description: str | None = None,
        ipv4Unicast: IPV4Unicast | None = None,
        ipv6Unicast: IPV6Unicast | None = None,
        exportPolicy: list[str] | None = None,
        importPolicy: list[str] | None = None,
        peerAS: PeerAS | None = None,
        localAS: LocalAS | None = None,
        bfd: bool | None = None,
        timers: Timers | None = None,
        grStaleRouteTime: int | None = None,
        sendCommunityLarge: bool | None = None,
        sendCommunityStandard: bool | None = None,
        asPathOptions: AsPathOptions | None = None,
        sendDefaultRoute: SendDefaultRoute | None = None,
        keychain: str | None = None,
        clusterID: str | None = None,
        localPreference: int | None = None,
        multiHopMaxHop: int | None = None,
        nextHopSelf: bool | None = None,
        client: bool | None = None,
    ):
        self.configuredName = configuredName
        self.description = description
        self.ipv4Unicast = ipv4Unicast
        self.ipv6Unicast = ipv6Unicast
        self.exportPolicy = exportPolicy
        self.importPolicy = importPolicy
        self.peerAS = peerAS
        self.localAS = localAS
        self.bfd = bfd
        self.timers = timers
        self.grStaleRouteTime = grStaleRouteTime
        self.sendCommunityLarge = sendCommunityLarge
        self.sendCommunityStandard = sendCommunityStandard
        self.asPathOptions = asPathOptions
        self.sendDefaultRoute = sendDefaultRoute
        self.keychain = keychain
        self.clusterID = clusterID
        self.localPreference = localPreference
        self.multiHopMaxHop = multiHopMaxHop
        self.nextHopSelf = nextHopSelf
        self.client = client

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        if self.description is not None:
            _rval[Y_DESCRIPTION] = self.description
        if self.ipv4Unicast is not None:
            _rval[Y_IPV4UNICAST] = self.ipv4Unicast.to_input()
        if self.ipv6Unicast is not None:
            _rval[Y_IPV6UNICAST] = self.ipv6Unicast.to_input()
        if self.exportPolicy is not None:
            _rval[Y_EXPORTPOLICY] = self.exportPolicy
        if self.importPolicy is not None:
            _rval[Y_IMPORTPOLICY] = self.importPolicy
        if self.peerAS is not None:
            _rval[Y_PEERAS] = self.peerAS.to_input()
        if self.localAS is not None:
            _rval[Y_LOCALAS] = self.localAS.to_input()
        if self.bfd is not None:
            _rval[Y_BFD] = self.bfd
        if self.timers is not None:
            _rval[Y_TIMERS] = self.timers.to_input()
        if self.grStaleRouteTime is not None:
            _rval[Y_GRSTALEROUTETIME] = self.grStaleRouteTime
        if self.sendCommunityLarge is not None:
            _rval[Y_SENDCOMMUNITYLARGE] = self.sendCommunityLarge
        if self.sendCommunityStandard is not None:
            _rval[Y_SENDCOMMUNITYSTANDARD] = self.sendCommunityStandard
        if self.asPathOptions is not None:
            _rval[Y_ASPATHOPTIONS] = self.asPathOptions.to_input()
        if self.sendDefaultRoute is not None:
            _rval[Y_SENDDEFAULTROUTE] = self.sendDefaultRoute.to_input()
        if self.keychain is not None:
            _rval[Y_KEYCHAIN] = self.keychain
        if self.clusterID is not None:
            _rval[Y_CLUSTERID] = self.clusterID
        if self.localPreference is not None:
            _rval[Y_LOCALPREFERENCE] = self.localPreference
        if self.multiHopMaxHop is not None:
            _rval[Y_MULTIHOPMAXHOP] = self.multiHopMaxHop
        if self.nextHopSelf is not None:
            _rval[Y_NEXTHOPSELF] = self.nextHopSelf
        if self.client is not None:
            _rval[Y_CLIENT] = self.client
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupSpec | None':
        if obj:
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            _description = obj.get(Y_DESCRIPTION)
            _ipv4Unicast = IPV4Unicast.from_input(obj.get(Y_IPV4UNICAST))
            _ipv6Unicast = IPV6Unicast.from_input(obj.get(Y_IPV6UNICAST))
            _exportPolicy = obj.get(Y_EXPORTPOLICY)
            _importPolicy = obj.get(Y_IMPORTPOLICY)
            _peerAS = PeerAS.from_input(obj.get(Y_PEERAS))
            _localAS = LocalAS.from_input(obj.get(Y_LOCALAS))
            _bfd = obj.get(Y_BFD)
            _timers = Timers.from_input(obj.get(Y_TIMERS))
            _grStaleRouteTime = obj.get(Y_GRSTALEROUTETIME)
            _sendCommunityLarge = obj.get(Y_SENDCOMMUNITYLARGE)
            _sendCommunityStandard = obj.get(Y_SENDCOMMUNITYSTANDARD)
            _asPathOptions = AsPathOptions.from_input(obj.get(Y_ASPATHOPTIONS))
            _sendDefaultRoute = SendDefaultRoute.from_input(obj.get(Y_SENDDEFAULTROUTE))
            _keychain = obj.get(Y_KEYCHAIN)
            _clusterID = obj.get(Y_CLUSTERID)
            _localPreference = obj.get(Y_LOCALPREFERENCE)
            _multiHopMaxHop = obj.get(Y_MULTIHOPMAXHOP)
            _nextHopSelf = obj.get(Y_NEXTHOPSELF)
            _client = obj.get(Y_CLIENT)
            return BGPGroupSpec(
                configuredName=_configuredName,
                description=_description,
                ipv4Unicast=_ipv4Unicast,
                ipv6Unicast=_ipv6Unicast,
                exportPolicy=_exportPolicy,
                importPolicy=_importPolicy,
                peerAS=_peerAS,
                localAS=_localAS,
                bfd=_bfd,
                timers=_timers,
                grStaleRouteTime=_grStaleRouteTime,
                sendCommunityLarge=_sendCommunityLarge,
                sendCommunityStandard=_sendCommunityStandard,
                asPathOptions=_asPathOptions,
                sendDefaultRoute=_sendDefaultRoute,
                keychain=_keychain,
                clusterID=_clusterID,
                localPreference=_localPreference,
                multiHopMaxHop=_multiHopMaxHop,
                nextHopSelf=_nextHopSelf,
                client=_client,
            )
        return None  # pragma: no cover


class BGPGroupStatus:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        numPeers: int | None = None,
        numPeersOperDown: int | None = None,
        numPeersUnknown: int | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.numPeers = numPeers
        self.numPeersOperDown = numPeersOperDown
        self.numPeersUnknown = numPeersUnknown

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
        if self.numPeers is not None:
            _rval[Y_NUMPEERS] = self.numPeers
        if self.numPeersOperDown is not None:
            _rval[Y_NUMPEERSOPERDOWN] = self.numPeersOperDown
        if self.numPeersUnknown is not None:
            _rval[Y_NUMPEERSUNKNOWN] = self.numPeersUnknown
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroupStatus | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _numPeers = obj.get(Y_NUMPEERS)
            _numPeersOperDown = obj.get(Y_NUMPEERSOPERDOWN)
            _numPeersUnknown = obj.get(Y_NUMPEERSUNKNOWN)
            return BGPGroupStatus(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                numPeers=_numPeers,
                numPeersOperDown=_numPeersOperDown,
                numPeersUnknown=_numPeersUnknown,
            )
        return None  # pragma: no cover


class Transport:
    def __init__(
        self,
        localAddress: str | None = None,
        passiveMode: bool | None = None,
        tcpMSS: int | None = None,
    ):
        self.localAddress = localAddress
        self.passiveMode = passiveMode
        self.tcpMSS = tcpMSS

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.localAddress is not None:
            _rval[Y_LOCALADDRESS] = self.localAddress
        if self.passiveMode is not None:
            _rval[Y_PASSIVEMODE] = self.passiveMode
        if self.tcpMSS is not None:
            _rval[Y_TCPMSS] = self.tcpMSS
        return _rval

    @staticmethod
    def from_input(obj) -> 'Transport | None':
        if obj:
            _localAddress = obj.get(Y_LOCALADDRESS)
            _passiveMode = obj.get(Y_PASSIVEMODE)
            _tcpMSS = obj.get(Y_TCPMSS)
            return Transport(
                localAddress=_localAddress,
                passiveMode=_passiveMode,
                tcpMSS=_tcpMSS,
            )
        return None  # pragma: no cover


class BGPGroup:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BGPGroupSpec | None = None,
        status: BGPGroupStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BGPGROUP_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPGroup | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BGPGroupSpec.from_input(obj.get(Y_SPEC, None))
            _status = BGPGroupStatus.from_input(obj.get(Y_STATUS))
            return BGPGroup(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BGPGroupList:
    def __init__(
        self,
        items: list[BGPGroup],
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
    def from_input(obj) -> 'BGPGroupList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BGPGroupList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

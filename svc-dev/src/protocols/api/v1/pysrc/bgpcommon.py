#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *

ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV4_UNICAST = 'IPV4-UNICAST'
ENUM_SENDDEFAULTROUTEADDRESSFAMILYENUM_IPV6_UNICAST = 'IPV6-UNICAST'

ENUM_REMOVEPRIVATEASMODEENUM_DISABLED = 'DISABLED'
ENUM_REMOVEPRIVATEASMODEENUM_REPLACE = 'REPLACE'
ENUM_REMOVEPRIVATEASMODEENUM_DELETE = 'DELETE'
Y_ENABLED = 'enabled'
Y_ADVERTISEIPV6NEXTHOPS = 'advertiseIPV6NextHops'
Y_PREFIXLIMIT = 'prefixLimit'
Y_RECEIVEIPV6NEXTHOPS = 'receiveIPV6NextHops'
Y_ADVERTISEDEFAULTROUTE = 'advertiseDefaultRoute'
Y_PREFIXLIMITRECEIVED = 'prefixLimitReceived'
Y_PREFIXLIMITACCEPTED = 'prefixLimitAccepted'
Y_MAXRECEIVEDROUTES = 'maxReceivedRoutes'
Y_WARNINGTHRESHOLD = 'warningThreshold'
Y_LOGONLY = 'logOnly'
Y_HOLDTIME = 'holdTime'
Y_KEEPALIVE = 'keepAlive'
Y_CONNECTRETRY = 'connectRetry'
Y_MINIMUMADVERTISEMENTINTERVAL = 'minimumAdvertisementInterval'
Y_CLUSTERID = 'clusterID'
Y_LOCALPREFERENCE = 'localPreference'
Y_MULTIHOPMAXHOP = 'multiHopMaxHop'
Y_NEXTHOPSELF = 'nextHopSelf'
Y_CLIENT = 'client'
Y_HEALTH = 'health'
Y_HEALTHSCOREREASON = 'healthScoreReason'
Y_OPERATIONALSTATE = 'operationalState'
Y_LASTCHANGE = 'lastChange'
Y_SESSIONSTATE = 'sessionState'
Y_PEERAS = 'peerAS'
Y_LASTSTATE = 'lastState'
Y_LASTEVENT = 'lastEvent'
Y_NEGOTIATEDHOLDTIME = 'negotiatedHoldTime'
Y_NEGOTIATEDKEEPALIVEINTERVAL = 'negotiatedKeepaliveInterval'
Y_UNDERMAINTENANCE = 'underMaintenance'
Y_NUMPEERS = 'numPeers'
Y_NUMPEERSOPERDOWN = 'numPeersOperDown'
Y_NUMPEERSUNKNOWN = 'numPeersUnknown'
Y_IPV4UNICAST = 'ipv4Unicast'
Y_IPV6UNICAST = 'ipv6Unicast'
Y_EXPORTPOLICY = 'exportPolicy'
Y_IMPORTPOLICY = 'importPolicy'
Y_LOCALAS = 'localAS'
Y_BFD = 'bfd'
Y_TIMERS = 'timers'
Y_GRSTALEROUTETIME = 'grStaleRouteTime'
Y_SENDCOMMUNITYLARGE = 'sendCommunityLarge'
Y_SENDCOMMUNITYSTANDARD = 'sendCommunityStandard'
Y_ASPATHOPTIONS = 'asPathOptions'
Y_SENDDEFAULTROUTE = 'sendDefaultRoute'
Y_KEYCHAIN = 'keychain'
Y_AUTONOMOUSSYSTEM = 'autonomousSystem'
Y_PREPENDGLOBALAS = 'prependGlobalAS'
Y_PREPENDLOCALAS = 'prependLocalAS'
Y_ADDRESSFAMILY = 'addressFamily'
Y_ALLOWOWNAS = 'allowOwnAS'
Y_REMOVEPRIVATEAS = 'removePrivateAS'
Y_IGNOREPEERAS = 'ignorePeerAS'
Y_LEADINGONLY = 'leadingOnly'
Y_REMOVEPRIVATEASMODE = 'removePrivateASMode'
Y_RTC = 'rtc'


class RemovePrivateAS:
    def __init__(
        self,
        ignorePeerAS: bool,
        leadingOnly: bool,
        removePrivateASMode: str,
    ):
        self.ignorePeerAS = ignorePeerAS
        self.leadingOnly = leadingOnly
        self.removePrivateASMode = removePrivateASMode

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.ignorePeerAS is not None:
            _rval[Y_IGNOREPEERAS] = self.ignorePeerAS
        if self.leadingOnly is not None:
            _rval[Y_LEADINGONLY] = self.leadingOnly
        if self.removePrivateASMode is not None:
            _rval[Y_REMOVEPRIVATEASMODE] = self.removePrivateASMode
        return _rval

    @staticmethod
    def from_input(obj) -> 'RemovePrivateAS | None':
        if obj:
            _ignorePeerAS = obj.get(Y_IGNOREPEERAS, False)
            _leadingOnly = obj.get(Y_LEADINGONLY, False)
            _removePrivateASMode = obj.get(Y_REMOVEPRIVATEASMODE, "DISABLED")
            return RemovePrivateAS(
                ignorePeerAS=_ignorePeerAS,
                leadingOnly=_leadingOnly,
                removePrivateASMode=_removePrivateASMode,
            )
        return None  # pragma: no cover


class AsPathOptions:
    def __init__(
        self,
        allowOwnAS: int,
        removePrivateAS: RemovePrivateAS | None = None,
    ):
        self.allowOwnAS = allowOwnAS
        self.removePrivateAS = removePrivateAS

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.allowOwnAS is not None:
            _rval[Y_ALLOWOWNAS] = self.allowOwnAS
        if self.removePrivateAS is not None:
            _rval[Y_REMOVEPRIVATEAS] = self.removePrivateAS.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'AsPathOptions | None':
        if obj:
            _allowOwnAS = obj.get(Y_ALLOWOWNAS, 0)
            _removePrivateAS = RemovePrivateAS.from_input(obj.get(Y_REMOVEPRIVATEAS))
            return AsPathOptions(
                allowOwnAS=_allowOwnAS,
                removePrivateAS=_removePrivateAS,
            )
        return None  # pragma: no cover


class PrefixLimitAccepted:
    def __init__(
        self,
        maxReceivedRoutes: int | None = None,
        warningThreshold: int | None = None,
        logOnly: bool | None = None,
    ):
        self.maxReceivedRoutes = maxReceivedRoutes
        self.warningThreshold = warningThreshold
        self.logOnly = logOnly

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.maxReceivedRoutes is not None:
            _rval[Y_MAXRECEIVEDROUTES] = self.maxReceivedRoutes
        if self.warningThreshold is not None:
            _rval[Y_WARNINGTHRESHOLD] = self.warningThreshold
        if self.logOnly is not None:
            _rval[Y_LOGONLY] = self.logOnly
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixLimitAccepted | None':
        if obj:
            _maxReceivedRoutes = obj.get(Y_MAXRECEIVEDROUTES)
            _warningThreshold = obj.get(Y_WARNINGTHRESHOLD)
            _logOnly = obj.get(Y_LOGONLY)
            return PrefixLimitAccepted(
                maxReceivedRoutes=_maxReceivedRoutes,
                warningThreshold=_warningThreshold,
                logOnly=_logOnly,
            )
        return None  # pragma: no cover


class PrefixLimitReceived:
    def __init__(
        self,
        maxReceivedRoutes: int | None = None,
        warningThreshold: int | None = None,
        logOnly: bool | None = None,
    ):
        self.maxReceivedRoutes = maxReceivedRoutes
        self.warningThreshold = warningThreshold
        self.logOnly = logOnly

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.maxReceivedRoutes is not None:
            _rval[Y_MAXRECEIVEDROUTES] = self.maxReceivedRoutes
        if self.warningThreshold is not None:
            _rval[Y_WARNINGTHRESHOLD] = self.warningThreshold
        if self.logOnly is not None:
            _rval[Y_LOGONLY] = self.logOnly
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixLimitReceived | None':
        if obj:
            _maxReceivedRoutes = obj.get(Y_MAXRECEIVEDROUTES)
            _warningThreshold = obj.get(Y_WARNINGTHRESHOLD)
            _logOnly = obj.get(Y_LOGONLY)
            return PrefixLimitReceived(
                maxReceivedRoutes=_maxReceivedRoutes,
                warningThreshold=_warningThreshold,
                logOnly=_logOnly,
            )
        return None  # pragma: no cover


class PrefixLimit:
    def __init__(
        self,
        prefixLimitReceived: PrefixLimitReceived | None = None,
        prefixLimitAccepted: PrefixLimitAccepted | None = None,
    ):
        self.prefixLimitReceived = prefixLimitReceived
        self.prefixLimitAccepted = prefixLimitAccepted

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.prefixLimitReceived is not None:
            _rval[Y_PREFIXLIMITRECEIVED] = self.prefixLimitReceived.to_input()
        if self.prefixLimitAccepted is not None:
            _rval[Y_PREFIXLIMITACCEPTED] = self.prefixLimitAccepted.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'PrefixLimit | None':
        if obj:
            _prefixLimitReceived = PrefixLimitReceived.from_input(obj.get(Y_PREFIXLIMITRECEIVED))
            _prefixLimitAccepted = PrefixLimitAccepted.from_input(obj.get(Y_PREFIXLIMITACCEPTED))
            return PrefixLimit(
                prefixLimitReceived=_prefixLimitReceived,
                prefixLimitAccepted=_prefixLimitAccepted,
            )
        return None  # pragma: no cover


class IPV4Unicast:
    def __init__(
        self,
        enabled: bool | None = None,
        advertiseIPV6NextHops: bool | None = None,
        receiveIPV6NextHops: bool | None = None,
        prefixLimit: PrefixLimit | None = None,
    ):
        self.enabled = enabled
        self.advertiseIPV6NextHops = advertiseIPV6NextHops
        self.receiveIPV6NextHops = receiveIPV6NextHops
        self.prefixLimit = prefixLimit

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.advertiseIPV6NextHops is not None:
            _rval[Y_ADVERTISEIPV6NEXTHOPS] = self.advertiseIPV6NextHops
        if self.receiveIPV6NextHops is not None:
            _rval[Y_RECEIVEIPV6NEXTHOPS] = self.receiveIPV6NextHops
        if self.prefixLimit is not None:
            _rval[Y_PREFIXLIMIT] = self.prefixLimit.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPV4Unicast | None':
        if obj:
            _enabled = obj.get(Y_ENABLED)
            _advertiseIPV6NextHops = obj.get(Y_ADVERTISEIPV6NEXTHOPS)
            _receiveIPV6NextHops = obj.get(Y_RECEIVEIPV6NEXTHOPS)
            _prefixLimit = PrefixLimit.from_input(obj.get(Y_PREFIXLIMIT))
            return IPV4Unicast(
                enabled=_enabled,
                advertiseIPV6NextHops=_advertiseIPV6NextHops,
                receiveIPV6NextHops=_receiveIPV6NextHops,
                prefixLimit=_prefixLimit,
            )
        return None  # pragma: no cover


class IPV6Unicast:
    def __init__(
        self,
        enabled: bool | None = None,
        prefixLimit: PrefixLimit | None = None,
    ):
        self.enabled = enabled
        self.prefixLimit = prefixLimit

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.prefixLimit is not None:
            _rval[Y_PREFIXLIMIT] = self.prefixLimit.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'IPV6Unicast | None':
        if obj:
            _enabled = obj.get(Y_ENABLED)
            _prefixLimit = PrefixLimit.from_input(obj.get(Y_PREFIXLIMIT))
            return IPV6Unicast(
                enabled=_enabled,
                prefixLimit=_prefixLimit,
            )
        return None  # pragma: no cover


class LocalAS:
    def __init__(
        self,
        autonomousSystem: int,
        prependGlobalAS: bool | None = None,
        prependLocalAS: bool | None = None,
    ):
        self.autonomousSystem = autonomousSystem
        self.prependGlobalAS = prependGlobalAS
        self.prependLocalAS = prependLocalAS

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.autonomousSystem is not None:
            _rval[Y_AUTONOMOUSSYSTEM] = self.autonomousSystem
        if self.prependGlobalAS is not None:
            _rval[Y_PREPENDGLOBALAS] = self.prependGlobalAS
        if self.prependLocalAS is not None:
            _rval[Y_PREPENDLOCALAS] = self.prependLocalAS
        return _rval

    @staticmethod
    def from_input(obj) -> 'LocalAS | None':
        if obj:
            _autonomousSystem = obj.get(Y_AUTONOMOUSSYSTEM)
            _prependGlobalAS = obj.get(Y_PREPENDGLOBALAS)
            _prependLocalAS = obj.get(Y_PREPENDLOCALAS)
            return LocalAS(
                autonomousSystem=_autonomousSystem,
                prependGlobalAS=_prependGlobalAS,
                prependLocalAS=_prependLocalAS,
            )
        return None  # pragma: no cover


class PeerAS:
    def __init__(
        self,
        autonomousSystem: int,
    ):
        self.autonomousSystem = autonomousSystem

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.autonomousSystem is not None:
            _rval[Y_AUTONOMOUSSYSTEM] = self.autonomousSystem
        return _rval

    @staticmethod
    def from_input(obj) -> 'PeerAS | None':
        if obj:
            _autonomousSystem = obj.get(Y_AUTONOMOUSSYSTEM)
            return PeerAS(
                autonomousSystem=_autonomousSystem,
            )
        return None  # pragma: no cover


class SendDefaultRoute:
    def __init__(
        self,
        addressFamily: list[str],
        exportPolicy: str | None = None,
    ):
        self.addressFamily = addressFamily
        self.exportPolicy = exportPolicy

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.addressFamily is not None:
            _rval[Y_ADDRESSFAMILY] = self.addressFamily
        if self.exportPolicy is not None:
            _rval[Y_EXPORTPOLICY] = self.exportPolicy
        return _rval

    @staticmethod
    def from_input(obj) -> 'SendDefaultRoute | None':
        if obj:
            _addressFamily = obj.get(Y_ADDRESSFAMILY)
            _exportPolicy = obj.get(Y_EXPORTPOLICY)
            return SendDefaultRoute(
                addressFamily=_addressFamily,
                exportPolicy=_exportPolicy,
            )
        return None  # pragma: no cover


class Timers:
    def __init__(
        self,
        holdTime: int | None = None,
        keepAlive: int | None = None,
        connectRetry: int | None = None,
        minimumAdvertisementInterval: int | None = None,
    ):
        self.holdTime = holdTime
        self.keepAlive = keepAlive
        self.connectRetry = connectRetry
        self.minimumAdvertisementInterval = minimumAdvertisementInterval

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.holdTime is not None:
            _rval[Y_HOLDTIME] = self.holdTime
        if self.keepAlive is not None:
            _rval[Y_KEEPALIVE] = self.keepAlive
        if self.connectRetry is not None:
            _rval[Y_CONNECTRETRY] = self.connectRetry
        if self.minimumAdvertisementInterval is not None:
            _rval[Y_MINIMUMADVERTISEMENTINTERVAL] = self.minimumAdvertisementInterval
        return _rval

    @staticmethod
    def from_input(obj) -> 'Timers | None':
        if obj:
            _holdTime = obj.get(Y_HOLDTIME)
            _keepAlive = obj.get(Y_KEEPALIVE)
            _connectRetry = obj.get(Y_CONNECTRETRY)
            _minimumAdvertisementInterval = obj.get(Y_MINIMUMADVERTISEMENTINTERVAL)
            return Timers(
                holdTime=_holdTime,
                keepAlive=_keepAlive,
                connectRetry=_connectRetry,
                minimumAdvertisementInterval=_minimumAdvertisementInterval,
            )
        return None  # pragma: no cover


class BGPConfigCommon:
    def __init__(
        self,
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
    ):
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

    def to_input(self):  # pragma: no cover
        _rval = {}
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
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPConfigCommon | None':
        if obj:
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
            return BGPConfigCommon(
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
            )
        return None  # pragma: no cover


class BGPGroupStatusCommon:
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
    def from_input(obj) -> 'BGPGroupStatusCommon | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _numPeers = obj.get(Y_NUMPEERS)
            _numPeersOperDown = obj.get(Y_NUMPEERSOPERDOWN)
            _numPeersUnknown = obj.get(Y_NUMPEERSUNKNOWN)
            return BGPGroupStatusCommon(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                numPeers=_numPeers,
                numPeersOperDown=_numPeersOperDown,
                numPeersUnknown=_numPeersUnknown,
            )
        return None  # pragma: no cover


class BGPPeerCommon:
    def __init__(
        self,
        clusterID: str | None = None,
        localPreference: int | None = None,
        multiHopMaxHop: int | None = None,
        nextHopSelf: bool | None = None,
        client: bool | None = None,
    ):
        self.clusterID = clusterID
        self.localPreference = localPreference
        self.multiHopMaxHop = multiHopMaxHop
        self.nextHopSelf = nextHopSelf
        self.client = client

    def to_input(self):  # pragma: no cover
        _rval = {}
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
    def from_input(obj) -> 'BGPPeerCommon | None':
        if obj:
            _clusterID = obj.get(Y_CLUSTERID)
            _localPreference = obj.get(Y_LOCALPREFERENCE)
            _multiHopMaxHop = obj.get(Y_MULTIHOPMAXHOP)
            _nextHopSelf = obj.get(Y_NEXTHOPSELF)
            _client = obj.get(Y_CLIENT)
            return BGPPeerCommon(
                clusterID=_clusterID,
                localPreference=_localPreference,
                multiHopMaxHop=_multiHopMaxHop,
                nextHopSelf=_nextHopSelf,
                client=_client,
            )
        return None  # pragma: no cover


class BGPPeerStateCommon:
    def __init__(
        self,
        health: int | None = None,
        healthScoreReason: str | None = None,
        operationalState: str | None = None,
        lastChange: str | None = None,
        sessionState: str | None = None,
        peerAS: int | None = None,
        lastState: str | None = None,
        lastEvent: str | None = None,
        negotiatedHoldTime: int | None = None,
        negotiatedKeepaliveInterval: int | None = None,
        underMaintenance: bool | None = None,
        enabled: bool | None = None,
    ):
        self.health = health
        self.healthScoreReason = healthScoreReason
        self.operationalState = operationalState
        self.lastChange = lastChange
        self.sessionState = sessionState
        self.peerAS = peerAS
        self.lastState = lastState
        self.lastEvent = lastEvent
        self.negotiatedHoldTime = negotiatedHoldTime
        self.negotiatedKeepaliveInterval = negotiatedKeepaliveInterval
        self.underMaintenance = underMaintenance
        self.enabled = enabled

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
        if self.sessionState is not None:
            _rval[Y_SESSIONSTATE] = self.sessionState
        if self.peerAS is not None:
            _rval[Y_PEERAS] = self.peerAS
        if self.lastState is not None:
            _rval[Y_LASTSTATE] = self.lastState
        if self.lastEvent is not None:
            _rval[Y_LASTEVENT] = self.lastEvent
        if self.negotiatedHoldTime is not None:
            _rval[Y_NEGOTIATEDHOLDTIME] = self.negotiatedHoldTime
        if self.negotiatedKeepaliveInterval is not None:
            _rval[Y_NEGOTIATEDKEEPALIVEINTERVAL] = self.negotiatedKeepaliveInterval
        if self.underMaintenance is not None:
            _rval[Y_UNDERMAINTENANCE] = self.underMaintenance
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        return _rval

    @staticmethod
    def from_input(obj) -> 'BGPPeerStateCommon | None':
        if obj:
            _health = obj.get(Y_HEALTH)
            _healthScoreReason = obj.get(Y_HEALTHSCOREREASON)
            _operationalState = obj.get(Y_OPERATIONALSTATE)
            _lastChange = obj.get(Y_LASTCHANGE)
            _sessionState = obj.get(Y_SESSIONSTATE)
            _peerAS = obj.get(Y_PEERAS)
            _lastState = obj.get(Y_LASTSTATE)
            _lastEvent = obj.get(Y_LASTEVENT)
            _negotiatedHoldTime = obj.get(Y_NEGOTIATEDHOLDTIME)
            _negotiatedKeepaliveInterval = obj.get(Y_NEGOTIATEDKEEPALIVEINTERVAL)
            _underMaintenance = obj.get(Y_UNDERMAINTENANCE)
            _enabled = obj.get(Y_ENABLED)
            return BGPPeerStateCommon(
                health=_health,
                healthScoreReason=_healthScoreReason,
                operationalState=_operationalState,
                lastChange=_lastChange,
                sessionState=_sessionState,
                peerAS=_peerAS,
                lastState=_lastState,
                lastEvent=_lastEvent,
                negotiatedHoldTime=_negotiatedHoldTime,
                negotiatedKeepaliveInterval=_negotiatedKeepaliveInterval,
                underMaintenance=_underMaintenance,
                enabled=_enabled,
            )
        return None  # pragma: no cover


class RTC:
    def __init__(
        self,
        enabled: bool | None = None,
        advertiseDefaultRoute: bool | None = None,
    ):
        self.enabled = enabled
        self.advertiseDefaultRoute = advertiseDefaultRoute

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.advertiseDefaultRoute is not None:
            _rval[Y_ADVERTISEDEFAULTROUTE] = self.advertiseDefaultRoute
        return _rval

    @staticmethod
    def from_input(obj) -> 'RTC | None':
        if obj:
            _enabled = obj.get(Y_ENABLED)
            _advertiseDefaultRoute = obj.get(Y_ADVERTISEDEFAULTROUTE)
            return RTC(
                enabled=_enabled,
                advertiseDefaultRoute=_advertiseDefaultRoute,
            )
        return None  # pragma: no cover


class DefaultBGPConfigCommon:
    def __init__(
        self,
        rtc: RTC | None = None,
    ):
        self.rtc = rtc

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.rtc is not None:
            _rval[Y_RTC] = self.rtc.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'DefaultBGPConfigCommon | None':
        if obj:
            _rtc = RTC.from_input(obj.get(Y_RTC))
            return DefaultBGPConfigCommon(
                rtc=_rtc,
            )
        return None  # pragma: no cover


class L2VPNEVPN:
    def __init__(
        self,
        enabled: bool | None = None,
        advertiseIPV6NextHops: bool | None = None,
        prefixLimit: PrefixLimit | None = None,
    ):
        self.enabled = enabled
        self.advertiseIPV6NextHops = advertiseIPV6NextHops
        self.prefixLimit = prefixLimit

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.advertiseIPV6NextHops is not None:
            _rval[Y_ADVERTISEIPV6NEXTHOPS] = self.advertiseIPV6NextHops
        if self.prefixLimit is not None:
            _rval[Y_PREFIXLIMIT] = self.prefixLimit.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'L2VPNEVPN | None':
        if obj:
            _enabled = obj.get(Y_ENABLED)
            _advertiseIPV6NextHops = obj.get(Y_ADVERTISEIPV6NEXTHOPS)
            _prefixLimit = PrefixLimit.from_input(obj.get(Y_PREFIXLIMIT))
            return L2VPNEVPN(
                enabled=_enabled,
                advertiseIPV6NextHops=_advertiseIPV6NextHops,
                prefixLimit=_prefixLimit,
            )
        return None  # pragma: no cover

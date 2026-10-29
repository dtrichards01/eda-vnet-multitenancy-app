#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_BLACKHOLE = 'blackhole'
Y_BLACKHOLESENDICMP = 'blackholeSendICMP'
Y_RESOLVE = 'resolve'
Y_BFD = 'bfd'
Y_NEXTHOPS = 'nexthops'
Y_IPPREFIX = 'ipPrefix'
Y_ENABLED = 'enabled'
Y_LOCALADDRESS = 'localAddress'
Y_LOCALDISCRIMINATOR = 'localDiscriminator'
Y_REMOTEDISCRIMINATOR = 'remoteDiscriminator'


class BFD:
    def __init__(
        self,
        enabled: bool | None = None,
        localAddress: str | None = None,
        localDiscriminator: int | None = None,
        remoteDiscriminator: int | None = None,
    ):
        self.enabled = enabled
        self.localAddress = localAddress
        self.localDiscriminator = localDiscriminator
        self.remoteDiscriminator = remoteDiscriminator

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.localAddress is not None:
            _rval[Y_LOCALADDRESS] = self.localAddress
        if self.localDiscriminator is not None:
            _rval[Y_LOCALDISCRIMINATOR] = self.localDiscriminator
        if self.remoteDiscriminator is not None:
            _rval[Y_REMOTEDISCRIMINATOR] = self.remoteDiscriminator
        return _rval

    @staticmethod
    def from_input(obj) -> 'BFD | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _localAddress = obj.get(Y_LOCALADDRESS)
            _localDiscriminator = obj.get(Y_LOCALDISCRIMINATOR)
            _remoteDiscriminator = obj.get(Y_REMOTEDISCRIMINATOR)
            return BFD(
                enabled=_enabled,
                localAddress=_localAddress,
                localDiscriminator=_localDiscriminator,
                remoteDiscriminator=_remoteDiscriminator,
            )
        return None  # pragma: no cover


class BFDGroup:
    def __init__(
        self,
        enabled: bool | None = None,
        localAddress: str | None = None,
    ):
        self.enabled = enabled
        self.localAddress = localAddress

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.enabled is not None:
            _rval[Y_ENABLED] = self.enabled
        if self.localAddress is not None:
            _rval[Y_LOCALADDRESS] = self.localAddress
        return _rval

    @staticmethod
    def from_input(obj) -> 'BFDGroup | None':
        if obj:
            _enabled = obj.get(Y_ENABLED, False)
            _localAddress = obj.get(Y_LOCALADDRESS)
            return BFDGroup(
                enabled=_enabled,
                localAddress=_localAddress,
            )
        return None  # pragma: no cover


class Nexthop:
    def __init__(
        self,
        ipPrefix: str,
        resolve: bool | None = None,
        bfd: BFD | None = None,
    ):
        self.ipPrefix = ipPrefix
        self.resolve = resolve
        self.bfd = bfd

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.ipPrefix is not None:
            _rval[Y_IPPREFIX] = self.ipPrefix
        if self.resolve is not None:
            _rval[Y_RESOLVE] = self.resolve
        if self.bfd is not None:
            _rval[Y_BFD] = self.bfd.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'Nexthop | None':
        if obj:
            _ipPrefix = obj.get(Y_IPPREFIX)
            _resolve = obj.get(Y_RESOLVE, False)
            _bfd = BFD.from_input(obj.get(Y_BFD))
            return Nexthop(
                ipPrefix=_ipPrefix,
                resolve=_resolve,
                bfd=_bfd,
            )
        return None  # pragma: no cover


class NexthopGroup:
    def __init__(
        self,
        blackhole: bool | None = None,
        blackholeSendICMP: bool | None = None,
        resolve: bool | None = None,
        bfd: BFDGroup | None = None,
        nexthops: list[Nexthop] | None = None,
    ):
        self.blackhole = blackhole
        self.blackholeSendICMP = blackholeSendICMP
        self.resolve = resolve
        self.bfd = bfd
        self.nexthops = nexthops

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.blackhole is not None:
            _rval[Y_BLACKHOLE] = self.blackhole
        if self.blackholeSendICMP is not None:
            _rval[Y_BLACKHOLESENDICMP] = self.blackholeSendICMP
        if self.resolve is not None:
            _rval[Y_RESOLVE] = self.resolve
        if self.bfd is not None:
            _rval[Y_BFD] = self.bfd.to_input()
        if self.nexthops is not None:
            _rval[Y_NEXTHOPS] = [x.to_input() for x in self.nexthops]
        return _rval

    @staticmethod
    def from_input(obj) -> 'NexthopGroup | None':
        if obj:
            _blackhole = obj.get(Y_BLACKHOLE, False)
            _blackholeSendICMP = obj.get(Y_BLACKHOLESENDICMP)
            _resolve = obj.get(Y_RESOLVE, False)
            _bfd = BFDGroup.from_input(obj.get(Y_BFD))
            _nexthops = []
            if obj.get(Y_NEXTHOPS) is not None:
                for x in obj.get(Y_NEXTHOPS):
                    _nexthops.append(Nexthop.from_input(x))
            return NexthopGroup(
                blackhole=_blackhole,
                blackholeSendICMP=_blackholeSendICMP,
                resolve=_resolve,
                bfd=_bfd,
                nexthops=_nexthops,
            )
        return None  # pragma: no cover

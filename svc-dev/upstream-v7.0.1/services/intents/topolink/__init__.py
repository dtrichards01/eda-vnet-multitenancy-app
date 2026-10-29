#!/usr/bin/env python3
# Module for support TopoLink crd

from .constants import *
from common.metadata import Metadata, Y_NAME


class TopoLinkSpecLinksItemLocal:
    def __init__(self,
                 interface: str,
                 interfaceResource: str,
                 node: str,):
        self.interface = interface
        self.interface_resource = interfaceResource
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.interface_resource is not None:
            _rval[Y_INTERFACERESOURCE] = self.interface_resource
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj):
        if obj:
            _interface = obj.get(Y_INTERFACE, None)
            _interfaceResource = obj.get(Y_INTERFACERESOURCE, None)
            _node = obj.get(Y_NODE, None)
            return TopoLinkSpecLinksItemLocal(
                interface=_interface,
                interfaceResource=_interfaceResource,
                node=_node,)
        return None  # pragma: no cover


class TopoLinkSpecLinksItemRemote:
    def __init__(self,
                 interface: str,
                 interfaceResource: str,
                 node: str,):
        self.interface = interface
        self.interface_resource = interfaceResource
        self.node = node

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.interface is not None:
            _rval[Y_INTERFACE] = self.interface
        if self.interface_resource is not None:
            _rval[Y_INTERFACERESOURCE] = self.interface_resource
        if self.node is not None:
            _rval[Y_NODE] = self.node
        return _rval

    @staticmethod
    def from_input(obj):
        if obj:
            _interface = obj.get(Y_INTERFACE, None)
            _interfaceResource = obj.get(Y_INTERFACERESOURCE, None)
            _node = obj.get(Y_NODE, None)
            return TopoLinkSpecLinksItemRemote(
                interface=_interface,
                interfaceResource=_interfaceResource,
                node=_node,)
        return None  # pragma: no cover


class TopoLinkSpecLinksItem:
    def __init__(self,
                 local: TopoLinkSpecLinksItemLocal,
                 remote: TopoLinkSpecLinksItemRemote,
                 speed: str,
                 type: str,):
        self.local = local
        self.remote = remote
        self.speed = speed
        self.type = type

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.local is not None:
            _rval[Y_LOCAL] = self.local.to_input()
        if self.remote is not None:
            _rval[Y_REMOTE] = self.remote.to_input()
        if self.speed is not None:
            _rval[Y_SPEED] = self.speed
        if self.type is not None:
            _rval[Y_TYPE] = self.type
        return _rval

    @staticmethod
    def from_input(obj):
        if obj:
            _local = TopoLinkSpecLinksItemLocal.from_input(obj.get(Y_LOCAL, None))
            _remote = TopoLinkSpecLinksItemRemote.from_input(obj.get(Y_REMOTE, None))
            _speed = obj.get(Y_SPEED, None)
            _type = obj.get(Y_TYPE, None)
            return TopoLinkSpecLinksItem(
                local=_local,
                remote=_remote,
                speed=_speed,
                type=_type,)
        return None  # pragma: no cover


class TopoLinkSpec:
    def __init__(self,
                 links: list[TopoLinkSpecLinksItem],):
        self.links = links

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.links is not None:
            _rval[Y_LINKS] = [y.to_input() for y in self.links]
        return _rval

    @staticmethod
    def from_input(obj):
        if obj:
            _links = [TopoLinkSpecLinksItem.from_input(y) for y in obj.get(Y_LINKS)] if obj.get(Y_LINKS) else []
            return TopoLinkSpec(
                links=_links,)
        return None  # pragma: no cover


class TopoLinkStatus:  # pragma: no cover

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj):
        if obj:
            return TopoLinkStatus()
        return None  # pragma: no cover


class TopoLink:
    def __init__(self,
                 metadata: Metadata,
                 spec: TopoLinkSpec,
                 status: TopoLinkStatus,):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj):
        if obj:
            _metadata = Metadata.from_input(obj.get(Y_METADATA)) if obj.get(Y_METADATA, None) else Metadata.from_name(obj.get(Y_NAME))
            _spec = TopoLinkSpec.from_input(obj.get(Y_SPEC, None))
            _status = TopoLinkStatus.from_input(obj.get(Y_STATUS, None))
            return TopoLink(
                metadata=_metadata,
                spec=_spec,
                status=_status,)
        return None  # pragma: no cover

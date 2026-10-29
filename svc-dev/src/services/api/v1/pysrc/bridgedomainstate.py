#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_CONFIGUREDNAME = 'configuredName'
Y_EVI = 'evi'
Y_VNI = 'vni'
Y_IMPORTTARGET = 'importTarget'
Y_EXPORTTARGET = 'exportTarget'
Y_TUNNELINDEX = 'tunnelIndex'
# Package objects (GVK Schemas)
BRIDGEDOMAINSTATE_SCHEMA = eda.Schema(group='services.eda.nokia.com', version='v1', kind='BridgeDomainState')


class BridgeDomainStateSpec:
    def __init__(
        self,
        configuredName: str | None = None,
        evi: int | None = None,
        vni: int | None = None,
        importTarget: str | None = None,
        exportTarget: str | None = None,
        tunnelIndex: int | None = None,
    ):
        self.configuredName = configuredName
        self.evi = evi
        self.vni = vni
        self.importTarget = importTarget
        self.exportTarget = exportTarget
        self.tunnelIndex = tunnelIndex

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.configuredName is not None:
            _rval[Y_CONFIGUREDNAME] = self.configuredName
        if self.evi is not None:
            _rval[Y_EVI] = self.evi
        if self.vni is not None:
            _rval[Y_VNI] = self.vni
        if self.importTarget is not None:
            _rval[Y_IMPORTTARGET] = self.importTarget
        if self.exportTarget is not None:
            _rval[Y_EXPORTTARGET] = self.exportTarget
        if self.tunnelIndex is not None:
            _rval[Y_TUNNELINDEX] = self.tunnelIndex
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainStateSpec | None':
        if obj:
            _configuredName = obj.get(Y_CONFIGUREDNAME)
            _evi = obj.get(Y_EVI)
            _vni = obj.get(Y_VNI)
            _importTarget = obj.get(Y_IMPORTTARGET)
            _exportTarget = obj.get(Y_EXPORTTARGET)
            _tunnelIndex = obj.get(Y_TUNNELINDEX)
            return BridgeDomainStateSpec(
                configuredName=_configuredName,
                evi=_evi,
                vni=_vni,
                importTarget=_importTarget,
                exportTarget=_exportTarget,
                tunnelIndex=_tunnelIndex,
            )
        return None  # pragma: no cover


class BridgeDomainStateStatus:
    def __init__(
        self,
    ):
        pass

    def to_input(self):  # pragma: no cover
        _rval = {}
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainStateStatus | None':
        if obj:
            return BridgeDomainStateStatus(
            )
        return None  # pragma: no cover


class BridgeDomainState:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: BridgeDomainStateSpec | None = None,
        status: BridgeDomainStateStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = BRIDGEDOMAINSTATE_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'BridgeDomainState | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = BridgeDomainStateSpec.from_input(obj.get(Y_SPEC, None))
            _status = BridgeDomainStateStatus.from_input(obj.get(Y_STATUS))
            return BridgeDomainState(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class BridgeDomainStateList:
    def __init__(
        self,
        items: list[BridgeDomainState],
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
    def from_input(obj) -> 'BridgeDomainStateList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return BridgeDomainStateList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

#!/usr/bin/env python3
# Auto-generated classes based on your _types.go file (with special logic for CRDs that embed metav1.ObjectMeta)
# The change on this file will be overwritten by running edabuilder create or generate.
import eda_common as eda

from . import Metadata, Y_NAME

from .constants import *
Y_ALARMNAME = 'alarmName'
Y_RESULT = 'result'
# Package objects (GVK Schemas)
ANALYZEALARM_SCHEMA = eda.Schema(group='protocols.eda.nokia.com', version='v1', kind='AnalyzeAlarm')


class AnalyzeAlarmSpec:
    def __init__(
        self,
        alarmName: str,
    ):
        self.alarmName = alarmName

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.alarmName is not None:
            _rval[Y_ALARMNAME] = self.alarmName
        return _rval

    @staticmethod
    def from_input(obj) -> 'AnalyzeAlarmSpec | None':
        if obj:
            _alarmName = obj.get(Y_ALARMNAME)
            return AnalyzeAlarmSpec(
                alarmName=_alarmName,
            )
        return None  # pragma: no cover


class AnalyzeAlarmStatus:
    def __init__(
        self,
        result: str | None = None,
    ):
        self.result = result

    def to_input(self):  # pragma: no cover
        _rval = {}
        if self.result is not None:
            _rval[Y_RESULT] = self.result
        return _rval

    @staticmethod
    def from_input(obj) -> 'AnalyzeAlarmStatus | None':
        if obj:
            _result = obj.get(Y_RESULT)
            return AnalyzeAlarmStatus(
                result=_result,
            )
        return None  # pragma: no cover


class AnalyzeAlarm:
    def __init__(
        self,
        metadata: Metadata | None = None,
        spec: AnalyzeAlarmSpec | None = None,
        status: AnalyzeAlarmStatus | None = None
    ):
        self.metadata = metadata
        self.spec = spec
        self.status = status

    def to_input(self):  # pragma: no cover
        _rval = {}
        _rval[Y_SCHEMA_KEY] = ANALYZEALARM_SCHEMA
        if self.metadata is not None:
            _rval[Y_NAME] = self.metadata.name
        if self.spec is not None:
            _rval[Y_SPEC] = self.spec.to_input()
        if self.status is not None:
            _rval[Y_STATUS] = self.status.to_input()
        return _rval

    @staticmethod
    def from_input(obj) -> 'AnalyzeAlarm | None':
        if obj:
            _metadata = (
                Metadata.from_input(obj.get(Y_METADATA))
                if obj.get(Y_METADATA, None)
                else Metadata.from_name(obj.get(Y_NAME))
            )
            _spec = AnalyzeAlarmSpec.from_input(obj.get(Y_SPEC, None))
            _status = AnalyzeAlarmStatus.from_input(obj.get(Y_STATUS))
            return AnalyzeAlarm(
                metadata=_metadata,
                spec=_spec,
                status=_status,
            )
        return None  # pragma: no cover


class AnalyzeAlarmList:
    def __init__(
        self,
        items: list[AnalyzeAlarm],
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
    def from_input(obj) -> 'AnalyzeAlarmList | None':
        if obj:
            _items = obj.get(Y_ITEMS, [])
            _listMeta = obj.get(Y_METADATA, None)
            return AnalyzeAlarmList(
                items=_items,
                listMeta=_listMeta,
            )
        return None  # pragma: no cover

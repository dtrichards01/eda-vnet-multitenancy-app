#!/usr/bin/env python3
import eda_state as estate


def list_db_ns(path: str, fields: list, ns=None):
    if ns:
        return estate.list_db(path=path, fields=fields, ns=ns)
    return estate.list_db(path=path, fields=fields)


def get_state_params(path: str, field_list: list, isleaflist: bool, ns=None):
    if isleaflist:
        try:
            stateresult_list = list_db_ns(path=path, fields=field_list, ns=ns)
        except:  # noqa
            return None
        if stateresult_list is None:
            return None
        return stateresult_list
    else:
        try:
            stateresult = next(list_db_ns(path=path, fields=field_list, ns=ns))
        except:  # noqa
            return None
        if stateresult is None:
            return None
        value = stateresult['value']
        return value

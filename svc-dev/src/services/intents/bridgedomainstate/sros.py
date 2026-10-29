#!/usr/bin/env python3
# import eda_config as ecfg
# import eda_common as eda
# import utils.schema as s
import eda_state as estate
from services.intents.common.utils import (
    ENUM_OPER_STATE_DOWN, VNET_LABEL
)
from utils.state import get_state_params, list_db_ns
from utils.paths import get_val_for_first_key
from services.intents.common.state import StateData
from services.intents.bridgedomainstate.common import BridgeDomainStateData, BridgeDomainStateHandler
from services.intents.common.imports import (
    bridgedomainstate as bdstate,
)


class SrosBaseStateHandler(BridgeDomainStateHandler):
    def handle_cr(self, cr_obj: bdstate.BridgeDomainState, node: str, vlan_ids: list, ns=None) -> BridgeDomainStateData:
        bd_configured_name = cr_obj.spec.configured_name
        self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node, ns=ns)
        jspath = f'.node{{.name=="{node}"}}.sros.state.service.vpls{{.service-name=="{bd_configured_name}"}}'
        state_obj = BridgeDomainStateData(network_instance_state=StateData(jspath=jspath))
        bd_state = None
        try:
            bd_state = next(list_db_ns(ns=ns, 
                path=jspath,
                fields=[
                    'oper-state'
                ]
            ))
        except Exception as e:  # pragma: no cover
            print('exception...', e)
        if bd_state is not None:
            value = bd_state['value']
            state_obj.network_instance_state.oper_state = value.get('oper-state', ENUM_OPER_STATE_DOWN)
            # No VXLANInterface for SROS
        return state_obj

    def subscribe_and_store_normdata(self, cr_obj: bdstate.BridgeDomainState, node: str, ns=None):
        bd_name = cr_obj.metadata.name
        bd_configured_name = cr_obj.spec.configured_name
        eda_path_pfx = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.bridgedomain{{.name=="{bd_name}"}}'
        state_path_pfx = f'.node{{.name=="{node}"}}.sros.state.service.vpls{{.service-name=="{bd_configured_name}"}}.fdb'

        # activeEntries for bridgedomain
        path_state = get_state_params(f'{state_path_pfx}.statistics', ['in-use', 'total'], False, ns=ns)
        active_entries = 0
        total_entries = 0
        if path_state is not None:
            active_entries = path_state.get('in-use', 0)
            total_entries = path_state.get('total', 0)
        valuestr = {'activeEntries': active_entries, 'totalEntries': total_entries}
        if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
            valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
        estate.update_db(path=f'{eda_path_pfx}.statistics', value=valuestr)

        # duplicate macs detection
        dup_macs = get_state_params(f'{state_path_pfx}.mac', ['address', 'last-update', 'type'], True, ns=ns)
        for dup_mac in dup_macs:
            address = get_val_for_first_key(dup_mac['path'], "address")
            last_upd = dup_mac['value']['last-update']
            mac_type = dup_mac['value']['type']
            if mac_type == 'bgp-evpn-duplicate-detection':
                pathstr = f'{eda_path_pfx}.duplicateMacEntry{{.address=="{address}"}}'
                valuestr = {'detectionTime': last_upd}
                if cr_obj.metadata.labels is not None and cr_obj.metadata.labels.get(VNET_LABEL, None) is not None:
                    valuestr['virtualNetwork'] = cr_obj.metadata.labels.get(VNET_LABEL)
                estate.update_db(path=pathstr, value=valuestr)

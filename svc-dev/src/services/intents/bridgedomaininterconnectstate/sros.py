#!/usr/bin/env python3
from services.intents.common.imports import (
    bridgedomaininterconnectstate as api_bdintcstate,
    bridgedomainstate as api_bdstate
)
from utils.state import get_state_params
from utils.paths import get_val_for_first_key
import eda_state as estate
from services.intents.common.state import InterconnectStateData, get_state_data
from services.intents.common.utils import (
    ENUM_OPER_STATE_DOWN,
    EdaUtils,
    BGP_INSTANCE_ID_1,
    BGP_INSTANCE_ID_2
)


class SrosStateHandler:
    def handle_cr(self, intc_obj: api_bdintcstate.BridgeDomainInterconnectState,
                  bd_state_obj: api_bdstate.BridgeDomainState,
                  node_name: str) -> InterconnectStateData:

        bd_configured_name = bd_state_obj.spec.configured_name
        self.subscribe_and_store_normdata(intc_obj=intc_obj, bd_state_obj=bd_state_obj, node=node_name)
        jspath = f'.node{{.name=="{node_name}"}}.sros.state.service.vpls{{.service-name=="{bd_configured_name}"}}'
        nw_state_obj = get_state_data(path=jspath, fields=['oper-state'])

        return InterconnectStateData(network_instance_state=nw_state_obj)

    def subscribe_and_store_normdata(self, intc_obj: api_bdintcstate.BridgeDomainInterconnectState, bd_state_obj: api_bdstate.BridgeDomainState, node: str):
        bd_configured_name = bd_state_obj.spec.configured_name
        eda_path_pfx = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.bridgedomaininterconnect{{.name=="{intc_obj.metadata.name}"}}'
        state_path_pfx = f'.node{{.name=="{node}"}}.sros.state.service.vpls{{.service-name=="{bd_configured_name}"}}.fdb'

        # activeEntries for bridgedomain
        path_state = get_state_params(f'{state_path_pfx}.statistics', ['in-use', 'total'], False)
        active_entries = 0
        total_entries = 0
        if path_state is not None:
            active_entries = path_state.get('in-use', 0)
            total_entries = path_state.get('total', 0)
        valuestr = {'activeEntries': active_entries, 'totalEntries': total_entries}
        estate.update_db(path=f'{eda_path_pfx}.statistics', value=valuestr)

        # duplicate macs detection
        dup_macs = get_state_params(f'{state_path_pfx}.mac', ['address', 'last-update', 'type'], True)
        for dup_mac in dup_macs:
            address = get_val_for_first_key(dup_mac['path'], "address")
            last_upd = dup_mac['value']['last-update']
            mac_type = dup_mac['value']['type']
            if mac_type == 'bgp-evpn-duplicate-detection':
                pathstr = f'{eda_path_pfx}.duplicateMacEntry{{.address=="{address}"}}'
                valuestr = {'detectionTime': last_upd}
                estate.update_db(path=pathstr, value=valuestr)

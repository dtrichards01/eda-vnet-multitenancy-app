#!/usr/bin/env python3
from services.intents.common.imports import (
    bridgedomaininterconnectstate as api_bdintcstate,
    bridgedomainstate as api_bdstate
)
from services.intents.common.utils import (
    ENUM_OPER_STATE_DOWN,
    EdaUtils,
    BGP_INSTANCE_ID_1,
    BGP_INSTANCE_ID_2
)
from common.constants import DEFAULT_VXLAN_IF_INDEX
from utils.state import get_state_params
from utils.paths import get_val_for_first_key
from services.intents.common.state import InterconnectStateData, get_state_data
import eda_state as estate


class SrlStateHandler:
    def handle_cr(self, intc_obj: api_bdintcstate.BridgeDomainInterconnectState,
                  bd_state_obj: api_bdstate.BridgeDomainState,
                  node_name: str) -> InterconnectStateData:

        bd_configured_name = bd_state_obj.spec.configured_name
        self.subscribe_and_store_normdata(intc_obj=intc_obj, bd_state_obj=bd_state_obj, node=node_name)
        bd_state_path = f'.node{{.name=="{node_name}"}}.srl.network-instance{{.name=="{bd_configured_name}"}}'
        nw_state_obj = get_state_data(path=bd_state_path, fields=['oper-state', 'oper-down-reason'])

        # get vxlan interface state if its EVPNVXLAN
        vxlan_intf_state_obj = None
        if bd_state_obj.spec and bd_state_obj.spec.tunnel_index:
            vxlan_intf_name = f'vxlan{DEFAULT_VXLAN_IF_INDEX}.{bd_state_obj.spec.tunnel_index}'
            vxlan_intf_state_path = f'{bd_state_path}.vxlan-interface{{.name=="{vxlan_intf_name}"}}'
            vxlan_intf_state_obj = get_state_data(path=vxlan_intf_state_path, fields=['oper-state', 'oper-down-reason'])

        # get primary bgp instance state
        primary_bgp_instance_state_path = f'{bd_state_path}.protocols.bgp-evpn.bgp-instance{{.id=={BGP_INSTANCE_ID_1}}}'
        primary_bgp_instance_state_obj = get_state_data(path=primary_bgp_instance_state_path, fields=['oper-state', 'oper-down-reason'])

        # get interconnect bgp instance state
        interconnect_bgp_instance_state_path = f'{bd_state_path}.protocols.bgp-evpn.bgp-instance{{.id=={BGP_INSTANCE_ID_2}}}'
        interconnect_bgp_instance_state_obj = get_state_data(path=interconnect_bgp_instance_state_path, fields=['oper-state', 'oper-down-reason'])

        return InterconnectStateData(
            network_instance_state=nw_state_obj,
            vxlan_intf_state=vxlan_intf_state_obj,
            primary_bgp_instance_state=primary_bgp_instance_state_obj,
            interconnect_bgp_instance_state=interconnect_bgp_instance_state_obj)

    def subscribe_and_store_normdata(self, intc_obj: api_bdintcstate.BridgeDomainInterconnectState, bd_state_obj: api_bdstate.BridgeDomainState, node: str):
        bd_configured_name = bd_state_obj.spec.configured_name
        eda_path_pfx = f'.node{{.name=="{node}"}}.normal.services_eda_nokia_com.v2.bridgedomaininterconnect{{.name=="{intc_obj.metadata.name}"}}'
        state_path_pfx = f'.node{{.name=="{node}"}}.srl.network-instance{{.name=="{bd_configured_name}"}}.bridge-table'

        # activeEntries for bridgedomain
        path_state = get_state_params(f'{state_path_pfx}.statistics', ['active-entries', 'total-entries'], False)
        active_entries = 0
        total_entries = 0
        if path_state is not None:
            active_entries = path_state.get('active-entries', 0)
            total_entries = path_state.get('total-entries', 0)
        valuestr = {'activeEntries': active_entries, 'totalEntries': total_entries}
        estate.update_db(path=f'{eda_path_pfx}.statistics', value=valuestr)

        # duplicate macs detection
        dup_macs = get_state_params(f'{state_path_pfx}.duplicate-entries.mac', ['address', 'dup-detect-time'], True)
        for dup_mac in dup_macs:
            address = get_val_for_first_key(dup_mac['path'], "address")
            last_upd = dup_mac['value']['dup-detect-time']
            pathstr = f'{eda_path_pfx}.duplicateMacEntry{{.address=="{address}"}}'
            valuestr = {'detectionTime': last_upd}
            estate.update_db(path=pathstr, value=valuestr)

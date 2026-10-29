#!/usr/bin/env python3
# script to handle IRBInterfaceState cr
import eda_common as eda
import eda_state as estate
from utils.log import log_msg
from services.intents.common.utils import (
    EdaUtils, ENUM_OPER_STATE_DOWN,
    TAG_OPER_DOWN_REASON, ENUM_OPER_STATE_UNKNOWN, ENUM_OPER_STATE_UP, ENUM_OPER_STATE_DEGRADED,
    TAG_JSPATH, AlarmUtils
)
from services.intents.irbinterfacestate.handlers import get_state_handler
import services.alarms.pysrc.alarms as afunc
from utils.timestamp import calculate_last_change
from services.intents.common.imports import (
    irbinterfacestate as api_irbintfstate,
    irbinterface as api_irbintf,
)


def process_state_cr(cr):
    log_msg('IRBInterfaceState CR:', dict=cr)
    cr_obj = api_irbintfstate.IRBInterfaceState.from_input(cr)
    irb_if_states = []
    num_intf_down = 0
    num_intf_up = 0
    num_intf_unknown = 0
    bd_name = cr_obj.spec.bridge_domain
    # for nxos and eos, interface VlanXXX represents irb interface,
    jspath = f'.apps.bridgedomain{{.name=="{bd_name}"}}'
    try:
        vlan_states = estate.list_db(
            path=f'{jspath}.vlan',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting vlanstates for bridgedomain {bd_name}')

    try:
        bif_states = estate.list_db(
            path=f'{jspath}.bridgeinterface',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting bridgeInterface for bridgedomain {bd_name}')

    bd_vlans_ids = {}
    if vlan_states is not None:
        for vlan_state in vlan_states:
            value = vlan_state['value']
            vlan_nodes = value.get('nodes', [])
            vlan_id = value.get('vlanID', None)
            if vlan_id is not None:
                for n in vlan_nodes:
                    v_ids = bd_vlans_ids.setdefault(n, set())
                    v_ids.add(vlan_id)

    if bif_states is not None:
        for bif_state in bif_states:
            value = bif_state['value']
            vlan_nodes = value.get('nodes', [])
            vlan_id = value.get('vlanID', None)
            if vlan_id is not None:
                for n in vlan_nodes:
                    v_ids = bd_vlans_ids.setdefault(n, set())
                    v_ids.add(vlan_id)

    jspaths = []
    vendor_specific_down_reasons = ''
    targets_affected = set()
    if cr_obj.spec.interfaces:
        for node_irb_if in cr_obj.spec.interfaces:
            vlan_ids = list(bd_vlans_ids.get(node_irb_if.node, set()))
            state_handler = get_state_handler(node_irb_if.operating_system)
            if_state_obj, if_state_extra_params = state_handler.handle_cr(router=cr_obj.spec.router_configured_name, node_irb_if=node_irb_if, vlan_ids=vlan_ids)
            if if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UP:
                num_intf_up += 1
            elif if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_UNKNOWN:
                num_intf_unknown += 1
            elif if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] == ENUM_OPER_STATE_DOWN:
                num_intf_down += 1
                if if_state_extra_params[TAG_OPER_DOWN_REASON]:
                    vendor_specific_down_reasons += f', ({node_irb_if.node},{node_irb_if.node_interface}): {if_state_extra_params[TAG_OPER_DOWN_REASON]}'
                jspaths.append(if_state_extra_params[TAG_JSPATH])
                targets_affected.add(node_irb_if.node)
            if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE] = get_crd_compliant_irb_intf_intf_oper_state(if_state_obj[api_irbintf.constants.Y_OPERATIONALSTATE])
            irb_if_states.append(if_state_obj)

    oper_state = EdaUtils.calculate_operational_state(len(irb_if_states), num_intf_up, num_intf_down, num_intf_unknown)
    if oper_state == ENUM_OPER_STATE_DOWN:
        raise_irb_intf_down_alarm(cr_name=cr_obj.metadata.name,
                                  jspaths=jspaths,
                                  vendor_specific_down_reasons=vendor_specific_down_reasons,
                                  targets_affected=[{"name": target} for target in targets_affected])
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        raise_irb_intf_degraded_alarm(cr_name=cr_obj.metadata.name,
                                      jspaths=jspaths,
                                      vendor_specific_down_reasons=vendor_specific_down_reasons,
                                      targets_affected=[{"name": target} for target in targets_affected])

    last_change = calculate_last_change(cr_name=f'irbif-{cr_obj.metadata.name}', curr_oper_state=oper_state)

    eda.update_cr(
        schema=api_irbintf.IRBINTERFACE_SCHEMA,
        name=cr_obj.metadata.name,
        status={
            api_irbintf.constants.Y_OPERATIONALSTATE: get_crd_compliant_irb_intf_oper_state(oper_state),
            api_irbintf.constants.Y_LASTCHANGETIME: last_change,
            api_irbintf.constants.Y_INTERFACES: irb_if_states
        }
    )

    # add interfacename for router state
    rif_path = f'.apps.router{{.name=="{cr_obj.spec.router}"}}.irbinterface{{.name=="{cr_obj.metadata.name}"}}'
    estate.update_db(path=rif_path, value={
        api_irbintf.constants.Y_OPERATIONALSTATE: oper_state,
        "targetsAffected": list(targets_affected)
    })


def raise_irb_intf_down_alarm(cr_name: str, jspaths: str,
                              vendor_specific_down_reasons: str, targets_affected: list):
    afunc.raise_irb_interface_down_alarm(
        name=AlarmUtils.get_irb_interface_down_alarm_name(cr_name),
        resource=cr_name,
        probable_cause=f'The IRBInterface will be "down" when the sub-interface associated with the IRBInterface is "down"{vendor_specific_down_reasons}',
        remedial_action='Verify the operational state of the sub-interface created by the IRBInterface',
        jspath=jspaths,
        targets_affected=targets_affected,
    )


def raise_irb_intf_degraded_alarm(cr_name: str, jspaths: str,
                                  vendor_specific_down_reasons: str, targets_affected: list):
    afunc.raise_irb_interface_degraded_alarm(
        name=AlarmUtils.get_irb_interface_degraded_alarm_name(cr_name),
        resource=cr_name,
        probable_cause=f'The IRBInterface is operationally "degraded"{vendor_specific_down_reasons}',
        remedial_action='Verify the operational state of the sub-interface created by the IRBInterface',
        jspath=jspaths,
        targets_affected=targets_affected,
    )


def get_crd_compliant_irb_intf_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_irbintf.ENUM_IRBINTERFACESTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_irbintf.ENUM_IRBINTERFACESTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_irbintf.ENUM_IRBINTERFACESTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_irbintf.ENUM_IRBINTERFACESTATUS_OPERATIONAL_STATE_UNKNOWN


def get_crd_compliant_irb_intf_intf_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_irbintf.ENUM_INTERFACESTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_irbintf.ENUM_INTERFACESTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_irbintf.ENUM_IRBINTERFACESTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_irbintf.ENUM_IRBINTERFACESTATUS_OPERATIONAL_STATE_UNKNOWN

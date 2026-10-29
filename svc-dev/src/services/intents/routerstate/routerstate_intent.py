#!/usr/bin/env python3
# script to handle RouterState cr
import eda_common as eda
import eda_state as estate
import utils.paths2 as path_utils2
from utils.log import log_msg
from services.intents.common.utils import (
    EdaUtils, TAG_OPER_STATE, ENUM_OPER_STATE_UP, ENUM_OPER_STATE_DOWN,
    ENUM_OPER_STATE_DEGRADED, ENUM_OPER_STATE_UNKNOWN,
    AlarmUtils
)
from common.alarm_constants import (
    ROUTER_DOWN, ROUTER_DEGRADED, BGPPEER_DOWN, BGPPEER_DEGRADED,
    OSPFINTERFACE_DOWN, OSPFINTERFACE_DEGRADED,
    ISISINTERFACE_DOWN, ISISINTERFACE_DEGRADED,
)
from services.intents.routerstate.handlers import get_state_handler
import services.alarms.pysrc.alarms as afunc
from utils.timestamp import calculate_last_change
from services.intents.routerstate.common import get_router_member_down_alarm_name
from services.intents.common.imports import (
    routerstate as api_routerstate,
    router as api_router,
    virtualnetwork as api_vnet,
    routedinterface as api_routedintf,
    routedinterfacestate as api_routedintfstate,
    vlanstate as api_vlanstate,
    irbinterface as api_irbintf,
    irbinterfacestate as api_irbintfstate,
)


def process_state_cr(cr):
    log_msg('RouterState CR:', dict=cr)
    cr_obj = api_routerstate.RouterState.from_input(cr)
    status = cr_obj.spec.to_input() if cr_obj.spec else {}
    status.pop(api_routerstate.constants.Y_CONFIGUREDNAME)
    try:
        rtr_nodes = estate.list_db(
            path=f'.apps.router{{.name=="{cr_obj.metadata.name}"}}.node',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting nodes for router {cr_obj.metadata.name}')
        rtr_nodes = None

    # calculate get router status from each node.
    nodes = status.setdefault(api_router.constants.Y_NODES, [])
    rtr_down = 0
    rtr_up = 0
    rtr_unknown = 0
    parent_alarm = []
    rtr_netinst_oper_state = ENUM_OPER_STATE_UNKNOWN
    if rtr_nodes is not None:
        for rs in rtr_nodes:
            path = rs.get('path')
            val = rs.get('value')
            parser = path_utils2.JPathParser(path)
            node_name = parser.get_last_value()  # last key is node name
            state_handler = get_state_handler(val['operatingSystem'])
            rtr_state_obj = state_handler.handle_cr(cr_obj=cr_obj, node=node_name)
            if rtr_state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_DOWN:
                rtr_down += 1
                process_router_member_down(cr_name=cr_obj.metadata.name,
                                           node_name=node_name,
                                           jspath=rtr_state_obj.network_instance_state.jspath,
                                           member_down_reason=rtr_state_obj.network_instance_state.oper_down_reason,
                                           parent_alarms=parent_alarm)
            elif rtr_state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_UP:
                rtr_up += 1
            elif rtr_state_obj.network_instance_state.oper_state == ENUM_OPER_STATE_UNKNOWN:
                rtr_unknown += 1
            if rtr_state_obj.vxlan_intf_state and rtr_state_obj.vxlan_intf_state.oper_state == ENUM_OPER_STATE_DOWN:
                AlarmUtils.raise_vxlan_intf_down_alarm(schema=api_router.ROUTER_SCHEMA,
                                                       cr_name=cr_obj.metadata.name,
                                                       node_name=node_name,
                                                       vxlan_intf_down_reason=rtr_state_obj.vxlan_intf_state.oper_down_reason,
                                                       jspath=rtr_state_obj.vxlan_intf_state.jspath,
                                                       parent_alarms=rtr_state_obj.vxlan_intf_state.parent_alarms)
            nodes.append(node_name)
    rtr_netinst_oper_state = EdaUtils.calculate_operational_state(total_num_states=len(nodes), num_up_states=rtr_up,
                                                                  num_down_states=rtr_down, num_unknown_states=rtr_unknown)

    status.setdefault(api_router.constants.Y_NUMNODES, len(nodes))

    targets_affected = set()
    rintf_oper_state, num_rintf, num_rintf_oper_down = calculate_oper_state_routed_intf(cr_obj.metadata.name, status, parent_alarm, targets_affected)

    irb_intf_oper_state, num_irb_intf, num_irb_intf_oper_down = calculate_oper_state_irb_intf(cr_obj.metadata.name, status, parent_alarm, targets_affected)

    bgp_peer_oper_state, num_bgp_peers, num_bgp_peers_down = calculate_oper_state_bgp_peer(cr_obj.metadata.name, status, parent_alarm,
                                                                                           targets_affected)

    ospf_oper_state, num_ospf_interfaces, num_ospf_interfaces_oper_down = calculate_ospf_oper_state(cr_obj.metadata.name, status, parent_alarm,
                                                                                                    targets_affected)

    isis_oper_state, num_isis_interfaces, num_isis_interfaces_oper_down = calculate_isis_oper_state(cr_obj.metadata.name, status, parent_alarm,
                                                                                                    targets_affected)

    oper_state = calculate_rtr_oper_state(cr_obj.metadata.name, rtr_netinst_oper_state, rintf_oper_state, irb_intf_oper_state, bgp_peer_oper_state, ospf_oper_state, isis_oper_state)
    alarm_name = None
    if oper_state == ENUM_OPER_STATE_DOWN:
        alarm_name = f'{ROUTER_DOWN}-{cr_obj.metadata.name}'
        raise_router_down_alarm(alarm_name=alarm_name, cr_name=cr_obj.metadata.name, parent_alarms=parent_alarm,
                                targets_affected=[{"name": target} for target in targets_affected])
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        alarm_name = f'{ROUTER_DEGRADED}-{cr_obj.metadata.name}'
        raise_router_degraded_alarm(alarm_name=alarm_name, cr_name=cr_obj.metadata.name, parent_alarms=parent_alarm,
                                    targets_affected=[{"name": target} for target in targets_affected])

    last_change = calculate_last_change(cr_name=f'rtr-{cr_obj.metadata.name}', curr_oper_state=oper_state)

    status[api_router.constants.Y_OPERATIONALSTATE] = get_crd_compliant_oper_state(oper_state)
    status[api_router.constants.Y_LASTCHANGETIME] = last_change

    db_status = {
        api_vnet.constants.Y_OPERATIONALSTATE: oper_state,
        api_vnet.constants.Y_NUMIRBINTERFACES: num_irb_intf,
        api_vnet.constants.Y_NUMIRBINTERFACESOPERDOWN: num_irb_intf_oper_down,
        api_vnet.constants.Y_NUMROUTEDINTERFACES: num_rintf,
        api_vnet.constants.Y_NUMROUTEDINTERFACESOPERDOWN: num_rintf_oper_down,
        api_vnet.constants.Y_NUMBGPPEERS: num_bgp_peers,
        api_vnet.constants.Y_NUMBGPPEERSOPERDOWN: num_bgp_peers_down,
        api_vnet.constants.Y_NODES: status[api_router.constants.Y_NODES],
        api_vnet.constants.Y_NUMOSPFINTERFACES: num_ospf_interfaces,
        api_vnet.constants.Y_NUMOSPFINTERFACESOPERDOWN: num_ospf_interfaces_oper_down,
        api_vnet.constants.Y_NUMISISINTERFACES: num_isis_interfaces,
        api_vnet.constants.Y_NUMISISINTERFACESOPERDOWN: num_isis_interfaces_oper_down,
        'alarmName': alarm_name,
        'targetsAffected': list(targets_affected)
    }

    estate.update_db(path=f'.apps.router{{.name=="{cr_obj.metadata.name}"}}.status',
                     value=db_status)

    eda.update_cr(
        schema=api_router.ROUTER_SCHEMA,
        name=cr_obj.metadata.name,
        status=status
    )


def calculate_oper_state_bgp_peer(rtr_name: str, status: dict, parent_alarm: list[str],
                                  targets_affected: set):
    try:
        bgp_peers = estate.list_db(
            path=f'.apps.cr.services_eda_nokia_com.v2.router{{.name=="{rtr_name}"}}.bgppeer',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting bgppeers for router {rtr_name}')
        bgp_peers = None
    bgp_peers_names = status.setdefault(api_router.constants.Y_BGPPEERS, [])
    num_bgp_peers_down = 0
    num_bgp_peers_up = 0
    num_bgp_peers_unknown = 0
    bgp_peer_oper_state = ENUM_OPER_STATE_UNKNOWN
    if bgp_peers is not None:
        for peer in bgp_peers:
            val = peer.get('value')
            node_name = val.get("node")
            if val[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
                num_bgp_peers_down += 1
                parent_alarm.append(f'{BGPPEER_DOWN}-{val["bgpPeerName"]}')
                targets_affected.add(node_name)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_DEGRADED:
                parent_alarm.append(f'{BGPPEER_DEGRADED}-{val["bgpPeerName"]}')
                targets_affected.add(node_name)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
                num_bgp_peers_up += 1
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
                num_bgp_peers_unknown += 1
            bgp_peers_names.append(val['bgpPeerName'])
        bgp_peer_oper_state = calculate_cumulative_oper_state(len(bgp_peers_names), num_bgp_peers_up, num_bgp_peers_down, num_bgp_peers_unknown)
    return bgp_peer_oper_state, len(bgp_peers_names), num_bgp_peers_down


def calculate_oper_state_routed_intf(rtr_name: str, status: dict, parent_alarm: list[str], targets_affected: set):
    try:
        rtr_ifs = estate.list_db(
            path=f'.apps.router{{.name=="{rtr_name}"}}.routedinterface',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting routedInterfaces for router {rtr_name}')
        rtr_ifs = None
    r_interfaces = status.setdefault(api_router.constants.Y_ROUTEDINTERFACES, [])
    num_rif_down = 0
    num_rif_up = 0
    num_rif_unknown = 0
    # TODO (thadhani): If no routed interfaces defined, will rtr_ifs be empty or None type object?
    r_intf_oper_state = ENUM_OPER_STATE_UNKNOWN
    if rtr_ifs is not None:
        for rf in rtr_ifs:
            path = rf.get('path')
            val = rf.get('value')
            parser = path_utils2.JPathParser(path)
            name = parser.get_last_value()  # last key is name
            rintf_targets_affected = val.get("targetsAffected")
            if val[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
                num_rif_down += 1
                parent_alarm.append(AlarmUtils.get_routed_interface_down_alarm_name(cr_name=name))
                targets_affected.update(rintf_targets_affected)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
                num_rif_up += 1
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_DEGRADED:
                parent_alarm.append(AlarmUtils.get_routed_interface_degraded_alarm_name(cr_name=name))
                targets_affected.update(rintf_targets_affected)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
                num_rif_unknown += 1
            r_interfaces.append(name)
        r_intf_oper_state = calculate_cumulative_oper_state(len(r_interfaces), num_rif_up, num_rif_down, num_rif_unknown)
    return r_intf_oper_state, len(r_interfaces), num_rif_down


def calculate_oper_state_irb_intf(rtr_name: str, status: dict, parent_alarm: list[str], targets_affected: set):
    try:
        irb_ifs = estate.list_db(
            path=f'.apps.router{{.name=="{rtr_name}"}}.irbinterface',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting irbInterfaces for router {rtr_name}')
        irb_ifs = None

    i_interfaces = status.setdefault(api_router.constants.Y_IRBINTERFACES, [])
    num_irb_if_down = 0
    num_irb_if_up = 0
    num_irb_if_unknown = 0
    irb_if_oper_state = ENUM_OPER_STATE_UNKNOWN
    if irb_ifs is not None:
        for irbif in irb_ifs:
            path = irbif.get('path')
            val = irbif.get('value')
            parser = path_utils2.JPathParser(path)
            name = parser.get_last_value()  # last key is name
            irb_intf_targets_affected = val.get("targetsAffected")
            if val[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
                num_irb_if_down += 1
                parent_alarm.append(AlarmUtils.get_irb_interface_down_alarm_name(cr_name=name))
                targets_affected.update(irb_intf_targets_affected)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
                num_irb_if_up += 1
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_DEGRADED:
                parent_alarm.append(AlarmUtils.get_irb_interface_degraded_alarm_name(cr_name=name))
                targets_affected.update(irb_intf_targets_affected)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
                num_irb_if_unknown += 1
            i_interfaces.append(name)
        irb_if_oper_state = calculate_cumulative_oper_state(len(i_interfaces), num_irb_if_up, num_irb_if_down, num_irb_if_unknown)
    return irb_if_oper_state, len(i_interfaces), num_irb_if_down


def calculate_cumulative_oper_state(num_dependencies: int, dependencies_up: int, dependencies_down: int, dependencies_unknown: int):
    if num_dependencies == 0:
        return None
    return EdaUtils.calculate_operational_state(total_num_states=num_dependencies, num_up_states=dependencies_up,
                                                num_down_states=dependencies_down, num_unknown_states=dependencies_unknown)


def calculate_rtr_oper_state(rtr_name: str, rtr_netinst_oper_state: str, r_intf_oper_state: str, irb_int_oper_state: str, bgp_peer_oper_state: str, ospf_oper_state: str, isis_oper_state: str):
    log_msg(f'network instance oper_state: {rtr_netinst_oper_state}, RoutedInterface oper_state: {r_intf_oper_state}, IRBInterface oper_state: {irb_int_oper_state}, BGPPeer oper_state: {bgp_peer_oper_state}, OSPF oper_state: {ospf_oper_state}, ISIS oper_state: {isis_oper_state} for Router: {rtr_name}', dict=None)
    intf_oper_states = [oper_state for oper_state in (r_intf_oper_state, irb_int_oper_state, bgp_peer_oper_state, ospf_oper_state, isis_oper_state) if oper_state is not None]
    all_oper_states = intf_oper_states + [rtr_netinst_oper_state]
    if any(oper_state == ENUM_OPER_STATE_UNKNOWN for oper_state in all_oper_states):
        return ENUM_OPER_STATE_UNKNOWN
    if rtr_netinst_oper_state == ENUM_OPER_STATE_DOWN or all(oper_state == ENUM_OPER_STATE_DOWN for oper_state in intf_oper_states):
        return ENUM_OPER_STATE_DOWN
    if all(oper_state == ENUM_OPER_STATE_UP for oper_state in all_oper_states):
        return ENUM_OPER_STATE_UP
    return ENUM_OPER_STATE_DEGRADED


def calculate_ospf_oper_state(rtr_name: str, status: dict, parent_alarm: list[str],
                              targets_affected: set):
    try:
        ospf_interfaces = estate.list_db(
            path=f'.apps.cr.services_eda_nokia_com.v2.router{{.name=="{rtr_name}"}}.ospfinterface',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting ospfinterfaces for router {rtr_name}')
        ospf_interfaces = None
    ospf_instances = status.setdefault(api_router.constants.Y_OSPFINSTANCES, [])

    num_ospf_if_down = 0
    num_ospf_if_up = 0
    num_ospf_if_unknown = 0
    ospf_if_oper_state = ENUM_OPER_STATE_UNKNOWN
    num_ospf_if = 0
    if ospf_interfaces is not None:
        for ospf_if in ospf_interfaces:
            num_ospf_if += 1
            val = ospf_if.get('value')
            node_name = val.get("node")
            if val[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
                num_ospf_if_down += 1
                parent_alarm.append(f'{OSPFINTERFACE_DOWN}-{val["ospfInterfaceName"]}')
                targets_affected.add(node_name)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_DEGRADED:
                parent_alarm.append(f'{OSPFINTERFACE_DEGRADED}-{val["ospfInterfaceName"]}')
                targets_affected.add(node_name)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
                num_ospf_if_up += 1
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
                num_ospf_if_unknown += 1

            # construct ospf instance if to area to interfaces mapping
            # [{name: inst1, version: v2, areas: [{id: 5.3.2.2, interfaces: [if1, if2]}]}]
            instance_name = val.get("ospfInstanceName")
            area_id = val.get("areaID")
            if instance_name not in [inst['name'] for inst in ospf_instances]:
                ospf_instances.append({'name': instance_name, 'version': val.get("version"), 'areas': []})
            instance = next(inst for inst in ospf_instances if inst['name'] == instance_name)
            if area_id not in [area['id'] for area in instance['areas']]:
                instance['areas'].append({'id': area_id, 'interfaces': []})
            area = next(ar for ar in instance['areas'] if ar['id'] == area_id)
            area['interfaces'].append(val.get("ospfInterfaceName"))

        ospf_if_oper_state = calculate_cumulative_oper_state(num_ospf_if, num_ospf_if_up, num_ospf_if_down, num_ospf_if_unknown)
    return ospf_if_oper_state, num_ospf_if, num_ospf_if_down


def calculate_isis_oper_state(rtr_name: str, status: dict, parent_alarm: list[str],
                              targets_affected: set):
    try:
        isis_interfaces = estate.list_db(
            path=f'.apps.cr.services_eda_nokia_com.v2.router{{.name=="{rtr_name}"}}.isisinterface',
            fields=[
                '**'
            ]
        )
    except:  # noqa  # pragma: no cover
        print(f'**exception during getting isisinterfaces for router {rtr_name}')
        isis_interfaces = None

    num_isis_if_down = 0
    num_isis_if_up = 0
    num_isis_if_unknown = 0
    isis_if_oper_state = ENUM_OPER_STATE_UNKNOWN
    num_isis_if = 0
    isis_instance_name = None
    isis_instance_interfaces = []
    if isis_interfaces is not None:
        for isis_if in isis_interfaces:
            num_isis_if += 1
            val = isis_if.get('value')
            node_names = val.get("nodes", [])
            if val[TAG_OPER_STATE] == ENUM_OPER_STATE_DOWN:
                num_isis_if_down += 1
                parent_alarm.append(f'{ISISINTERFACE_DOWN}-{val["isisInterfaceName"]}')
                targets_affected.update(node_names)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_DEGRADED:
                parent_alarm.append(f'{ISISINTERFACE_DEGRADED}-{val["isisInterfaceName"]}')
                targets_affected.update(node_names)
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UP:
                num_isis_if_up += 1
            elif val[TAG_OPER_STATE] == ENUM_OPER_STATE_UNKNOWN:
                num_isis_if_unknown += 1

            isis_instance_name = val.get("isisInstanceName")
            isis_instance_interfaces.append(val.get("isisInterfaceName"))

        if isis_instance_name is not None:
            status[api_router.constants.Y_ISISINSTANCE] = {'name': isis_instance_name, 'interfaces': isis_instance_interfaces}
        isis_if_oper_state = calculate_cumulative_oper_state(num_isis_if, num_isis_if_up, num_isis_if_down, num_isis_if_unknown)
    return isis_if_oper_state, num_isis_if, num_isis_if_down


def process_router_member_down(cr_name: str, node_name: str, jspath: str, member_down_reason: str, parent_alarms: list[str]):
    router_member_down_alarm_name = raise_router_member_down_alarm(cr_name=cr_name, node_name=node_name,
                                                                   jspath=jspath, member_down_reason=member_down_reason)
    if router_member_down_alarm_name is not None:
        parent_alarms.append(router_member_down_alarm_name)
        router_member_path = f'.apps.router{{.name=="{cr_name}"}}.memberalarm{{.nodename=="{node_name}"}}'
        estate.update_db(path=f'{router_member_path}', value={
            "alarmName": router_member_down_alarm_name,
        })


def raise_router_member_down_alarm(cr_name: str, node_name: str, jspath: str, member_down_reason: str) -> str:
    bd_member_down_alarm_name = get_router_member_down_alarm_name(cr_name=cr_name, node_name=node_name)
    probable_cause = " ".join([f'A Router member will be "{ENUM_OPER_STATE_DOWN}" when the network-instance ',
                               'on the concerned node is operationally down'])
    if member_down_reason:
        probable_cause += f': {member_down_reason}'
    afunc.raise_router_member_down_alarm(
        name=bd_member_down_alarm_name,
        resource=cr_name,
        probable_cause=probable_cause,
        remedial_action='Verify the operational state and health of the associated network-instance.',
        jspath=jspath,
        targets_affected=[{"name": node_name}],
    )
    return bd_member_down_alarm_name


def raise_router_down_alarm(alarm_name: str, cr_name: str, parent_alarms: list[str], targets_affected: list):
    afunc.raise_router_down_alarm(
        name=alarm_name,
        resource=cr_name,
        probable_cause=" ".join([f'The Router will be "{ENUM_OPER_STATE_DOWN}" when network-instances on all associated nodes are down or ',
                                 'all attached RoutedInterfaces, IRBInterfaces and BGPPeers are down']),
        remedial_action="Verify the operational state and health of the associated network-instance and attached RoutedInterfaces, IRBInterfaces and BGP Peers.",
        parent_alarm=parent_alarms,
        targets_affected=targets_affected
    )


def raise_router_degraded_alarm(alarm_name: str, cr_name: str, parent_alarms: list[str], targets_affected: list):
    afunc.raise_router_degraded_alarm(
        name=alarm_name,
        resource=cr_name,
        probable_cause=" ".join([f'The Router will be "{ENUM_OPER_STATE_DEGRADED}" when network-instances on some associated nodes are down or ',
                                 'some attached RoutedInterfaces, IRBInterfaces and BGPPeers are down']),
        remedial_action="Verify the operational state and health of the associated network-instance and attached RoutedInterfaces, IRBInterfaces and BGP Peers.",
        parent_alarm=parent_alarms,
        targets_affected=targets_affected
    )


def get_crd_compliant_oper_state(oper_state: str):
    if oper_state == ENUM_OPER_STATE_UP:
        return api_router.ENUM_ROUTERSTATUS_OPERATIONAL_STATE_UP
    elif oper_state == ENUM_OPER_STATE_DOWN:
        return api_router.ENUM_ROUTERSTATUS_OPERATIONAL_STATE_DOWN
    elif oper_state == ENUM_OPER_STATE_DEGRADED:
        return api_router.ENUM_ROUTERSTATUS_OPERATIONAL_STATE_DEGRADED
    elif oper_state == ENUM_OPER_STATE_UNKNOWN:
        return api_router.ENUM_ROUTERSTATUS_OPERATIONAL_STATE_UNKNOWN

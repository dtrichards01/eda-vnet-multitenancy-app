from utils.state import get_state_params


def get_router_member_down_alarm(router_name: str, node_name: str) -> str:
    router_member_path = f'.apps.router{{.name=="{router_name}"}}.memberalarm{{.nodename=="{node_name}"}}'
    router_member_state = get_state_params(router_member_path, ['alarmName'], False)
    if router_member_state is not None:
        return router_member_state.get('alarmName')

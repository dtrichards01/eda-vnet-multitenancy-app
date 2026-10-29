#!/usr/bin/env python3
import eda_common as eda
from filters.intents.common.filterqoscommon import Utils
from common.constants import PLATFORM_SRL, PLATFORM_SROS
from filters.intents.common.imports import (
    filter as api_filter,
    filterdeployment as api_filterdepl,
    mirrorfilterdeployment as api_mfilterdepl,
    prefixsetdeployment as api_psdepl,
)


class FilterUtils:
    @staticmethod
    def get_filter_types(cr, check_mac=True):
        """
        returns list of filter types that input filter can be used for.
        """
        filter_types = []
        check_ipv4 = True
        check_ipv6 = True
        cr_obj = api_filter.Filter.from_input(cr)
        for entry_obj in cr_obj.spec.entries:
            if check_ipv4 and entry_obj.type == api_filter.ENUM_ENTRY_TYPE_IPV4:
                filter_types.append(api_filter.ENUM_ENTRY_TYPE_IPV4)
                check_ipv4 = False
                continue
            elif check_ipv6 and entry_obj.type == api_filter.ENUM_ENTRY_TYPE_IPV6:
                filter_types.append(api_filter.ENUM_ENTRY_TYPE_IPV6)
                check_ipv6 = False
                continue
            elif check_mac and entry_obj.type == api_filter.ENUM_ENTRY_TYPE_MAC:
                filter_types.append(api_filter.ENUM_ENTRY_TYPE_MAC)
                check_mac = False
                continue
            elif entry_obj.type == api_filter.ENUM_ENTRY_TYPE_AUTO:
                if check_mac and FilterUtils.has_mac_config(entry=entry_obj.mac_entry):
                    filter_types.append(api_filter.ENUM_ENTRY_TYPE_MAC)
                    check_mac = False
                if check_ipv4 and Utils.has_ipv4_config(entry=entry_obj.ip_entry) and Utils.has_ipv6_specific_config(entry_obj.ip_entry) is False:
                    filter_types.append(api_filter.ENUM_ENTRY_TYPE_IPV4)
                    check_ipv4 = False
                if check_ipv6 and Utils.has_ipv6_config(entry=entry_obj.ip_entry) and Utils.has_ipv4_specific_config(entry_obj.ip_entry) is False:
                    filter_types.append(api_filter.ENUM_ENTRY_TYPE_IPV6)
                    check_ipv6 = False
            elif check_ipv4 is False and check_ipv6 is False and check_mac is False:
                # all filter types are found in filter entries
                break
        return filter_types

    @staticmethod
    def has_mac_config(entry: api_filter.MACEntry):
        if entry is not None:
            if (entry.ethertype is not None
                or entry.destination_mac is not None
                or entry.destination_mac_mask is not None
                or entry.source_mac is not None
                or entry.source_mac_mask is not None
                or entry.outer_vlanid_value is not None
                    or entry.outer_vlanid_range is not None):
                return True
        return False

    @staticmethod
    def create_filter_deployment(name, ftype, node_name):
        prefix = "fd"
        if ftype == api_filterdepl.ENUM_FILTERDEPLOYMENTSPEC_FILTER_TYPE_CPMFILTER:
            prefix = "cfd"
        eda.update_cr(schema=api_filterdepl.FILTERDEPLOYMENT_SCHEMA,
                      name=f'{prefix}-{name}-{node_name}',
                      spec={
                          'node': node_name,
                          'filter': name,
                          'filterType': ftype})

    @staticmethod
    def create_mirror_filter_deployment(name, node_name):
        prefix = "mfd"
        eda.update_cr(schema=api_mfilterdepl.MIRRORFILTERDEPLOYMENT_SCHEMA,
                      name=f'{prefix}-{name}-{node_name}',
                      spec={
                          'node': node_name,
                          'filter': name})

    @staticmethod
    def create_prefixset_deployment(name, node_name):
        eda.update_cr(schema=api_psdepl.PREFIXSETDEPLOYMENT_SCHEMA,
                      name=f'pfxset-dep-{name}-{node_name}',
                      spec={
                          'node': node_name,
                          'prefixSet': name})

    @staticmethod
    def create_prefixset_deployments_for_filter(filter_obj: api_filter.Filter, node_cr):
        """Create PrefixSetDeployment CRs for PrefixSets used in filter entries."""
        node_name = node_cr['metadata']['name']
        for entry in filter_obj.spec.entries:
            if entry.ip_entry is not None:
                if entry.ip_entry.source_prefix_sets is not None:
                    for pfxset_name in entry.ip_entry.source_prefix_sets:
                        FilterUtils.create_prefixset_deployment(name=pfxset_name, node_name=node_name)
                if entry.ip_entry.destination_prefix_sets is not None:
                    for pfxset_name in entry.ip_entry.destination_prefix_sets:
                        FilterUtils.create_prefixset_deployment(name=pfxset_name, node_name=node_name)

    @staticmethod
    def get_filter_entry_ids(cr, platform=PLATFORM_SRL):
        cr_obj = api_filter.Filter.from_input(cr)
        entry_id_map = {}
        for entry in cr_obj.spec.entries:
            if entry.type in [api_filter.ENUM_ENTRY_TYPE_IPV4, api_filter.ENUM_ENTRY_TYPE_AUTO] and entry.ip_entry and Utils.has_ipv6_specific_config(entry.ip_entry) is False:
                if Utils.has_ipv4_config(entry=entry.ip_entry) or entry.type == api_filter.ENUM_ENTRY_TYPE_IPV4:
                    ipv4_ids = entry_id_map.setdefault(api_filter.ENUM_ENTRY_TYPE_IPV4, [])
                    ipv4_ids.append(Utils.generate_entry_id(entries=ipv4_ids))
                    if platform == PLATFORM_SROS:
                        icmp_dscp_combinations = Utils.get_icmp_dscp_combinations(entry=entry)
                        # For SROS, each ICMP/DSCP combination requires a separate entry ID
                        for _ in range(1, len(icmp_dscp_combinations)):
                            ipv4_ids.append(Utils.generate_entry_id(entries=ipv4_ids))

            if entry.type in [api_filter.ENUM_ENTRY_TYPE_IPV6, api_filter.ENUM_ENTRY_TYPE_AUTO] and entry.ip_entry and Utils.has_ipv4_specific_config(entry.ip_entry) is False:
                if Utils.has_ipv6_config(entry=entry.ip_entry) or entry.type == api_filter.ENUM_ENTRY_TYPE_IPV6:
                    ipv6_ids = entry_id_map.setdefault(api_filter.ENUM_ENTRY_TYPE_IPV6, [])
                    ipv6_ids.append(Utils.generate_entry_id(entries=ipv6_ids))
                    if platform == PLATFORM_SROS:
                        icmp_dscp_combinations = Utils.get_icmp_dscp_combinations(entry=entry)
                        # For SROS, each ICMP/DSCP combination requires a separate entry ID
                        for _ in range(1, len(icmp_dscp_combinations)):
                            ipv6_ids.append(Utils.generate_entry_id(entries=ipv6_ids))

            if entry.type in [api_filter.ENUM_ENTRY_TYPE_MAC, api_filter.ENUM_ENTRY_TYPE_AUTO] and entry.mac_entry:
                if FilterUtils.has_mac_config(entry=entry.mac_entry) or entry.type == api_filter.ENUM_ENTRY_TYPE_MAC:
                    mac_ids = entry_id_map.setdefault(api_filter.ENUM_ENTRY_TYPE_MAC, [])
                    mac_ids.append(Utils.generate_entry_id(entries=mac_ids))

        return entry_id_map

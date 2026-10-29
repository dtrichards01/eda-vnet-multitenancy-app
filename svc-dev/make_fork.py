"""Create the dev Services App fork (v7.0.1-xns3) from the extracted upstream v7.0.1 source.

Adds an optional cross-namespace Interface reference to BridgeInterface (and VirtualNetwork
bridgeInterfaces), and a nodeNamespace on BridgeDomainDeployment, so a tenant-namespace
BridgeInterface can attach to a Platform-namespace Interface and configure the Platform node.
Cross-namespace use requires a Tenant resource (Service Tenancy app) in the Platform namespace
that grants the Interface and VLANs, and EVI/VNI/tunnel index values inside the tenant's ranges.
"""
import json
import os
import re
import shutil

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.join(HERE, "upstream-v7.0.1")
SRC = os.path.join(HERE, "src")
VERSION = "v7.0.1-xns3"
TENANCY_GROUP = "tenancy.dtrichards01.github.io"

IFNS_DESC = ("Namespace of the Interface. Defaults to the namespace of this resource. "
             "Dev build only: lets a tenant attach to a Platform Interface.")
NODENS_DESC = "Namespace of the node. Defaults to the namespace of this resource."


def patch(rel, old, new, count=1):
    path = os.path.join(SRC, rel)
    text = open(path, encoding="utf-8").read()
    found = text.count(old)
    if found != count:
        raise SystemExit("%s: expected %d match(es), found %d for:\n%s" % (rel, count, found, old))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))


# ---- fresh copy ----------------------------------------------------------
if os.path.exists(SRC):
    shutil.rmtree(SRC)
shutil.copytree(UP, SRC)

# ---- CRDs and OpenAPI schemas -------------------------------------------
def add_prop(spec_schema, name, desc):
    spec_schema.setdefault("properties", {})[name] = {"type": "string", "description": desc}


def crd_v2_spec(doc):
    for v in doc["spec"]["versions"]:
        if v["name"] == "v2":
            return v["schema"]["openAPIV3Schema"]["properties"]["spec"]
    raise SystemExit("no v2 in " + doc["metadata"]["name"])


def edit_crd(name, fn):
    path = os.path.join(SRC, "services", "crds", "services.eda.nokia.com_%s.yaml" % name)
    docs = [d for d in yaml.safe_load_all(open(path)) if d]
    for d in docs:
        fn(crd_v2_spec(d))
    with open(path, "w", newline="\n") as f:
        f.write("---\n")
        yaml.safe_dump_all(docs, f, sort_keys=False, width=1000)


def edit_oas(name, fn):
    path = os.path.join(SRC, "services", "openapiv3", "eda_oas_services.eda.nokia.com_%s.json" % name)
    oas = json.load(open(path))
    fn(oas["properties"]["spec"])
    with open(path, "w", newline="\n") as f:
        json.dump(oas, f, indent=2)


def bi(spec):
    add_prop(spec, "interfaceNamespace", IFNS_DESC)


def vnet(spec):
    add_prop(spec["properties"]["bridgeInterfaces"]["items"]["properties"]["spec"], "interfaceNamespace", IFNS_DESC)


def bdd(spec):
    add_prop(spec, "nodeNamespace", NODENS_DESC)


for name, fn in (("bridgeinterfaces", bi), ("virtualnetworks", vnet), ("bridgedomaindeployments", bdd)):
    edit_crd(name, fn)
    edit_oas(name, fn)

# ---- Python model: BridgeInterfaceSpec (also used by VirtualNetwork) -----
M = "services/api/v2/pysrc/bridgeinterface.py"
patch(M, "        split_horizon_group: str | None = None,\n    ):\n",
      "        split_horizon_group: str | None = None,\n        interface_namespace: str | None = None,\n    ):\n")
patch(M, "        self.split_horizon_group = split_horizon_group\n\n    def to_input(self):\n",
      "        self.split_horizon_group = split_horizon_group\n        self.interface_namespace = interface_namespace\n\n    def to_input(self):\n")
patch(M, "            _rval[constants.Y_SPLITHORIZONGROUP] = self.split_horizon_group\n        return _rval\n\n    @staticmethod\n    def from_input(obj) -> \"BridgeInterfaceSpec | None\":",
      "            _rval[constants.Y_SPLITHORIZONGROUP] = self.split_horizon_group\n        if self.interface_namespace is not None:\n            _rval[\"interfaceNamespace\"] = self.interface_namespace\n        return _rval\n\n    @staticmethod\n    def from_input(obj) -> \"BridgeInterfaceSpec | None\":")
patch(M, "            split_horizon_group=_split_horizon_group,\n        )\n\n\nclass BridgeInterfaceStatus",
      "            split_horizon_group=_split_horizon_group,\n            interface_namespace=obj.get(\"interfaceNamespace\"),\n        )\n\n\nclass BridgeInterfaceStatus")

# ---- Shared helpers: config CR name/namespace ----------------------------
U = "services/intents/common/utils.py"
patch(U, "import eda_common as eda\n", "import eda_common as eda\nfrom utils.schema import CONFIG_SCHEMA\n")
patch(U, "    def create_bridgedomain_deployment(bridgeDomain, node_name, bd_type=api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_DEFAULT):\n"
         "        # create bridgedomaindeployment cr for node.\n"
         "        eda.update_cr(schema=api_bridgedomaindepl.BRIDGEDOMAINDEPLOYMENT_SCHEMA,\n"
         "                      name=f'bdd-{bridgeDomain}-{node_name}',\n"
         "                      spec={\n"
         "                          'node': node_name,\n"
         "                          'bridgeDomain': bridgeDomain,\n"
         "                          'type': bd_type\n"
         "                      })\n",
      "    def create_bridgedomain_deployment(bridgeDomain, node_name, bd_type=api_bridgedomaindepl.ENUM_BRIDGEDOMAINDEPLOYMENTSPEC_TYPE_DEFAULT, node_namespace=None):\n"
      "        # create bridgedomaindeployment cr for node.\n"
      "        spec = {\n"
      "            'node': node_name,\n"
      "            'bridgeDomain': bridgeDomain,\n"
      "            'type': bd_type\n"
      "        }\n"
      "        if node_namespace:\n"
      "            spec['nodeNamespace'] = node_namespace\n"
      "        eda.update_cr(schema=api_bridgedomaindepl.BRIDGEDOMAINDEPLOYMENT_SCHEMA,\n"
      "                      name=f'bdd-{bridgeDomain}-{node_name}',\n"
      "                      spec=spec)\n\n"
      "    @staticmethod\n"
      "    def update_node_config(name, node_name, configs, config_ns=None, owner_ns=None):\n"
      "        # Config CRs for a node in another namespace live in that namespace, named after the owner namespace.\n"
      "        if not config_ns:\n"
      "            eda.update_cr(schema=CONFIG_SCHEMA, name=name, spec={'node-endpoint': node_name, 'configs': configs})\n"
      "            return\n"
      "        eda.update_cr(schema=CONFIG_SCHEMA, name=f'{owner_ns}-{name}', ns=config_ns,\n"
      "                      spec={'node-endpoint': node_name, 'configs': configs})\n")

# ---- subinterface config (SRL and SR OS) ---------------------------------
S = "services/intents/common/subifbase.py"
patch(S, "                             split_hor_grp,\n                             interface_index_pool_name):\n",
      "                             split_hor_grp,\n                             interface_index_pool_name,\n                             config_ns=None,\n                             owner_ns=None):\n")
patch(S, "        # create node config cr for vlan.\n"
         "        eda.update_cr(\n"
         "            schema=CONFIG_SCHEMA,\n"
         "            name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}',\n"
         "            spec={\n"
         "                'node-endpoint': node_name,\n"
         "                'configs': configs})\n\n"
         "        # return ret_subif_list for vlanstate CR.\n",
      "        # create node config cr for vlan.\n"
      "        EdaUtils.update_node_config(name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}', node_name=node_name,\n"
      "                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)\n\n"
      "        # return ret_subif_list for vlanstate CR.\n")
patch(S, "                             split_hor_grp,\n                             bridge_domain_type=None):\n",
      "                             split_hor_grp,\n                             bridge_domain_type=None,\n                             config_ns=None,\n                             owner_ns=None):\n")
patch(S, "        # create node config cr for vlan.\n"
         "        eda.update_cr(\n"
         "            schema=CONFIG_SCHEMA,\n"
         "            name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}',\n"
         "            spec={\n"
         "                'node-endpoint': node_name,\n"
         "                'configs': configs})\n"
         "        if include_mh_mode_cfg is True:\n",
      "        # create node config cr for vlan.\n"
      "        EdaUtils.update_node_config(name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}', node_name=node_name,\n"
      "                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)\n"
      "        if include_mh_mode_cfg is True:\n")
patch(S, "            eda.update_cr(\n"
         "                schema=CONFIG_SCHEMA,\n"
         "                name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}-mh',\n"
         "                spec={\n"
         "                    'node-endpoint': node_name,\n"
         "                    'configs': [\n"
         "                        {\n"
         "                            'path': path,\n"
         "                            \"config\": json.dumps(mh_mode_cfg),\n"
         "                            \"operation\": \"Update\"\n"
         "                        }\n"
         "                    ]})\n",
      "            EdaUtils.update_node_config(name=f'{cr_prefix}-cfg-{input_cr_name}-{node_name}-mh', node_name=node_name,\n"
      "                                        configs=[{'path': path, 'config': json.dumps(mh_mode_cfg), 'operation': 'Update'}],\n"
      "                                        config_ns=config_ns, owner_ns=owner_ns)\n")
patch(S, "from services.intents.common.utils import SrlUtils, SrosUtils, SRL_MAC_DD_ACTION, AlarmUtils, BGP_INSTANCE_ID_1\n",
      "from services.intents.common.utils import SrlUtils, SrosUtils, SRL_MAC_DD_ACTION, AlarmUtils, BGP_INSTANCE_ID_1, EdaUtils\n")

# ---- BridgeInterface handlers (SRL, SR OS) -------------------------------
for rel in ("services/intents/bridgeinterface/srl.py", "services/intents/bridgeinterface/sros.py"):
    patch(rel, "egress_ref_map, handle_uplink,\n                  bridge_domain_type=None):\n",
          "egress_ref_map, handle_uplink,\n                  bridge_domain_type=None, config_ns=None, owner_ns=None):\n")
patch("services/intents/bridgeinterface/srl.py",
      "                                                   interface_index_pool_name=interface_index_pool_name)\n",
      "                                                   interface_index_pool_name=interface_index_pool_name,\n"
      "                                                   config_ns=config_ns,\n"
      "                                                   owner_ns=owner_ns)\n")
patch("services/intents/bridgeinterface/sros.py",
      "                                                   bridge_domain_type=bridge_domain_type)\n",
      "                                                   bridge_domain_type=bridge_domain_type,\n"
      "                                                   config_ns=config_ns,\n"
      "                                                   owner_ns=owner_ns)\n")

# ---- BridgeInterface intent ---------------------------------------------
I = "services/intents/bridgeinterface/bridgeinterface_intent.py"
patch(I, "    init_globals_defaults(cr_obj)\n    node_intfs_infos = {}\n",
      "    init_globals_defaults(cr_obj)\n"
      "    node_intfs_infos = {}\n"
      "    if_ns = cr_obj.spec.interface_namespace or None\n"
      "    if if_ns == cr_obj.metadata.namespace:\n"
      "        if_ns = None\n"
      "    if if_ns is not None:\n"
      "        if cr_obj.spec.uplink is not None:\n"
      "            raise e.InvalidInput('uplink is not supported with interfaceNamespace')\n"
      "        if cr_obj.spec.ingress is not None or cr_obj.spec.egress is not None:\n"
      "            raise e.InvalidInput('ingress/egress policies are not supported with interfaceNamespace')\n"
      "    xns_args = {'config_ns': if_ns, 'owner_ns': cr_obj.metadata.namespace} if if_ns else {}\n")
patch(I, "    if_cr = ecfg.get_cr(schema=api_intfstate.INTERFACESTATE_SCHEMA, name=cr_obj.spec.interface)\n",
      "    if_cr = ecfg.get_cr(schema=api_intfstate.INTERFACESTATE_SCHEMA, name=cr_obj.spec.interface, ns=if_ns)\n")
patch(I, "        node_intfs.append(if_info)\n        EdaUtils.create_anycast_vtep_resources(if_state_obj, node)\n",
      "        node_intfs.append(if_info)\n"
      "        if if_ns is None:\n"
      "            EdaUtils.create_anycast_vtep_resources(if_state_obj, node)\n")
patch(I, "    for node_name, intf_infos in node_intfs_infos.items():\n        node_cr = nutils.get_node(name=node_name)\n",
      "    for node_name, intf_infos in node_intfs_infos.items():\n        node_cr = nutils.get_node(name=node_name, ns=if_ns)\n")
patch(I, "                EdaUtils.create_bridgedomain_deployment(bridgeDomain=cr_obj.spec.bridge_domain, node_name=node_name)\n\n"
         "            config_handler = get_config_handler(node_cr)\n",
      "                EdaUtils.create_bridgedomain_deployment(bridgeDomain=cr_obj.spec.bridge_domain, node_name=node_name, node_namespace=if_ns)\n\n"
      "            config_handler = get_config_handler(node_cr)\n"
      "            if if_ns is not None and node_cr['spec'].get('operatingSystem') not in ('srl', 'sros'):\n"
      "                raise e.InvalidInput('interfaceNamespace is supported only for SR Linux and SR OS nodes')\n")
patch(I, "                                                                 handle_uplink=False,\n"
         "                                                                 bridge_domain_type=bd_cr_obj.spec.type)\n",
      "                                                                 handle_uplink=False,\n"
      "                                                                 bridge_domain_type=bd_cr_obj.spec.type,\n"
      "                                                                 **xns_args)\n")
patch(I, "    EdaUtils.create_edge_interfaces(sub_interfaces=sub_if_list,\n",
      "    if if_ns is not None:\n"
      "        return\n"
      "    EdaUtils.create_edge_interfaces(sub_interfaces=sub_if_list,\n")

shutil.copy(os.path.join(HERE, "tenancy.py"), os.path.join(SRC, "services", "intents", "common", "tenancy.py"))
patch(I, "from services.intents.common.utils import EdaUtils\n",
      "from services.intents.common.utils import EdaUtils\nfrom services.intents.common import tenancy\n")
patch(I, "    bd_configured_name = bd_cr_obj.spec.configured_name if bd_cr_obj.spec.configured_name else cr_obj.spec.bridge_domain\n",
      "    bd_configured_name = bd_cr_obj.spec.configured_name if bd_cr_obj.spec.configured_name else cr_obj.spec.bridge_domain\n"
      "    if if_ns is not None:\n"
      "        tenancy.check_interface_grant(platform_ns=if_ns, tenant_ns=cr_obj.metadata.namespace,\n"
      "                                      interface=cr_obj.spec.interface, vlan_id=cr_obj.spec.vlan_id)\n")

# ---- BridgeDomainDeployment intent and handlers --------------------------
D = "services/intents/bridgedomaindeployment/bridgedomaindeployment_intent.py"
patch(D, "from services.intents.common.utils import EdaUtils\n",
      "from services.intents.common.utils import EdaUtils\nfrom services.intents.common import tenancy\n")
patch(D, "    node_cr = nutils.get_node(name=cr_obj.spec.node)\n"
         "    if node_cr is not None:\n"
         "        config_handler = get_config_handler(node_cr)\n"
         "        config_handler.handle_cr(cr_obj=cr_obj, node_cr=node_cr, bd_cr_obj=bd_cr_obj, allocations=bd_allocations)\n",
      "    node_ns = (cr.get('spec') or {}).get('nodeNamespace') or None\n"
      "    if node_ns == cr_obj.metadata.namespace:\n"
      "        node_ns = None\n"
      "    if node_ns is not None:\n"
      "        tenancy.check_allocations(platform_ns=node_ns, tenant_ns=cr_obj.metadata.namespace,\n"
      "                                  bd_cr_obj=bd_cr_obj, allocations=bd_allocations)\n"
      "    node_cr = nutils.get_node(name=cr_obj.spec.node, ns=node_ns)\n"
      "    if node_cr is not None:\n"
      "        config_handler = get_config_handler(node_cr)\n"
      "        if node_ns is None:\n"
      "            config_handler.handle_cr(cr_obj=cr_obj, node_cr=node_cr, bd_cr_obj=bd_cr_obj, allocations=bd_allocations)\n"
      "        elif node_cr['spec'].get(TAG_OS) in ('srl', 'sros'):\n"
      "            config_handler.handle_cr(cr_obj=cr_obj, node_cr=node_cr, bd_cr_obj=bd_cr_obj, allocations=bd_allocations,\n"
      "                                     config_ns=node_ns, owner_ns=cr_obj.metadata.namespace)\n"
      "        else:\n"
      "            raise e.InvalidInput('nodeNamespace is supported only for SR Linux and SR OS nodes')\n")
for rel in ("services/intents/bridgedomaindeployment/srl.py", "services/intents/bridgedomaindeployment/sros.py"):
    patch(rel, "bd_cr_obj: api_bridgedomain.BridgeDomain, allocations: dict):\n        node_name = node_cr[Y_METADATA][Y_NAME]\n",
          "bd_cr_obj: api_bridgedomain.BridgeDomain, allocations: dict, config_ns=None, owner_ns=None):\n        node_name = node_cr[Y_METADATA][Y_NAME]\n")
    patch(rel, "        eda.update_cr(schema=CONFIG_SCHEMA,\n"
               "                      name=f'bddcfg-{bd_cr_obj.metadata.name}-{node_name}',\n"
               "                      spec={'node-endpoint': node_name, 'configs': configs})\n",
          "        EdaUtils.update_node_config(name=f'bddcfg-{bd_cr_obj.metadata.name}-{node_name}', node_name=node_name,\n"
          "                                    configs=configs, config_ns=config_ns, owner_ns=owner_ns)\n")

# ---- state: read node state from the node namespace (xns3) ---------------
NODENS_LABEL = TENANCY_GROUP + "/node-namespace"
patch("utils/state.py", "def get_state_params(path: str, field_list: list, isleaflist: bool):\n",
      "def list_db_ns(path: str, fields: list, ns=None):\n"
      "    if ns:\n"
      "        return estate.list_db(path=path, fields=fields, ns=ns)\n"
      "    return estate.list_db(path=path, fields=fields)\n\n\n"
      "def get_state_params(path: str, field_list: list, isleaflist: bool, ns=None):\n")
patch("utils/state.py", "            stateresult_list = estate.list_db(\n                path=path,\n                fields=field_list,\n            )\n",
      "            stateresult_list = list_db_ns(path=path, fields=field_list, ns=ns)\n")
patch("utils/state.py", "            stateresult = next(estate.list_db(\n                path=path,\n                fields=field_list,\n            ))\n",
      "            stateresult = next(list_db_ns(path=path, fields=field_list, ns=ns))\n")


def ns_reads(rel, start=None, end=None):
    path = os.path.join(SRC, rel)
    text = open(path, encoding="utf-8").read()
    a = text.index(start) if start else 0
    b = text.index(end) if end else len(text)
    body = re.sub(r"get_state_params\((.*), (True|False)\)", r"get_state_params(\1, \2, ns=ns)", text[a:b])
    body = body.replace("estate.list_db(", "list_db_ns(ns=ns, ")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text[:a] + body + text[b:])


for rel in ("services/intents/bridgedomainstate/srl.py", "services/intents/bridgedomainstate/sros.py"):
    patch(rel, "from utils.state import get_state_params\n", "from utils.state import get_state_params, list_db_ns\n")
    patch(rel, "node: str, vlan_ids: list) -> BridgeDomainStateData:\n", "node: str, vlan_ids: list, ns=None) -> BridgeDomainStateData:\n")
    patch(rel, "self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node)\n", "self.subscribe_and_store_normdata(cr_obj=cr_obj, node=node, ns=ns)\n")
    patch(rel, "def subscribe_and_store_normdata(self, cr_obj: bdstate.BridgeDomainState, node: str):\n",
          "def subscribe_and_store_normdata(self, cr_obj: bdstate.BridgeDomainState, node: str, ns=None):\n")
    ns_reads(rel)

S = "services/intents/common/subifbase.py"
patch(S, "class SrlSubIfStateBase:\n    ENUM_NETINS_INTF_OPER_STATE_UP = 'up'\n\n"
         "    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface):\n",
      "class SrlSubIfStateBase:\n    ENUM_NETINS_INTF_OPER_STATE_UP = 'up'\n\n"
      "    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface, ns=None):\n")
patch(S, "class SrosSubIfStateBase:\n    ENUM_VPLS_SAP_OPER_STATE_UP = 'up'\n\n"
         "    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface):\n",
      "class SrosSubIfStateBase:\n    ENUM_VPLS_SAP_OPER_STATE_UP = 'up'\n\n"
      "    def handle_cr(self, schema, resource_name: str, bridgeDomain: str, subif_obj: api_vlanstate.Subinterface, ns=None):\n")
ns_reads(S, "class SrlSubIfStateBase:", "class EosSubIfBase:")

# BridgeDomainDeployment records the node namespace on the BridgeDomain node entry.
patch(D, "            'configs': [{'path': path, 'config': json.dumps({'name': cr_obj.spec.node, 'operatingSystem': node_cr['spec'].get(TAG_OS)})}]\n",
      "            'configs': [{'path': path, 'config': json.dumps(dict({'name': cr_obj.spec.node, 'operatingSystem': node_cr['spec'].get(TAG_OS)},\n"
      "                                                                 **({'nodeNamespace': node_ns} if node_ns else {})))}]\n")
B = "services/intents/bridgedomainstate/bridgedomainstate_intent.py"
patch(B, "            bd_state_obj = state_handler.handle_cr(cr_obj=cr_obj, node=node_name, vlan_ids=vlan_ids)\n",
      "            node_ns = val.get('nodeNamespace')\n"
      "            if node_ns:\n"
      "                bd_state_obj = state_handler.handle_cr(cr_obj=cr_obj, node=node_name, vlan_ids=vlan_ids, ns=node_ns)\n"
      "            else:\n"
      "                bd_state_obj = state_handler.handle_cr(cr_obj=cr_obj, node=node_name, vlan_ids=vlan_ids)\n")

# BridgeInterface labels its BridgeInterfaceState with the Interface namespace.
patch(I, "    eda.update_cr(\n        schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA,\n"
         "        name=cr_obj.metadata.name,\n        spec=spec,\n        labels=cr_obj.metadata.labels)\n",
      "    bis_labels = dict(cr_obj.metadata.labels or {})\n"
      "    if if_ns is not None:\n"
      "        bis_labels['%s'] = if_ns\n"
      "    eda.update_cr(\n        schema=api_bridgeintfstate.BRIDGEINTERFACESTATE_SCHEMA,\n"
      "        name=cr_obj.metadata.name,\n        spec=spec,\n        labels=bis_labels or None)\n" % NODENS_LABEL)
BS = "services/intents/bridgeinterfacestate/bridgeinterfacestate_intent.py"
patch(BS, "    jspaths = []\n    for subif_obj in cr_obj.spec.subinterfaces:\n        state_handler = get_state_handler(subif_obj.operating_system)\n"
          "        sub_if_state_obj, sub_if_extra_params = state_handler.handle_cr(schema=api_bridgeintf.BRIDGEINTERFACE_SCHEMA, resource_name=cr_obj.metadata.name, bridgeDomain=cr_obj.spec.bridge_domain_configured_name, subif_obj=subif_obj)\n",
      "    jspaths = []\n"
      "    node_ns = ((cr.get('metadata') or {}).get('labels') or {}).get('%s')\n"
      "    ns_args = {'ns': node_ns} if node_ns else {}\n"
      "    for subif_obj in cr_obj.spec.subinterfaces:\n        state_handler = get_state_handler(subif_obj.operating_system)\n"
      "        sub_if_state_obj, sub_if_extra_params = state_handler.handle_cr(schema=api_bridgeintf.BRIDGEINTERFACE_SCHEMA, resource_name=cr_obj.metadata.name, bridgeDomain=cr_obj.spec.bridge_domain_configured_name, subif_obj=subif_obj, **ns_args)\n"
      % NODENS_LABEL)

# ---- manifest, docs, PROJECT --------------------------------------------
inst = yaml.safe_load(open(os.path.join(HERE, "installed-manifest-v7.0.1.yaml")))
spec = inst["spec"]
spec["appInfo"].pop("appImageDigest", None)
spec["image"] = "ghcr.io/dtrichards01/private-eda-registry/services:" + VERSION
spec["description"] = ("DEV BUILD %s of the Nokia Services app. Adds interfaceNamespace on BridgeInterface, "
                       "enforced by Service Tenancy grants, for the Service Tenancy prototype. Not for production.\n" % VERSION)
manifest = {"apiVersion": "core.eda.nokia.com/v1", "kind": "Manifest", "metadata": {"name": "services"}, "spec": spec}
with open(os.path.join(SRC, "services", "manifest.yaml"), "w", newline="\n") as f:
    yaml.safe_dump(manifest, f, sort_keys=False, width=1000)

docs = os.path.join(SRC, "services", "docs")
for d in ("media", "snippets", "resources"):
    os.makedirs(os.path.join(docs, d), exist_ok=True)
    open(os.path.join(docs, d, ".gitkeep"), "w").close()
files = {
    "README.md": "# Services (dev build %s)\n\nNokia Services app v7.0.1 with an optional `interfaceNamespace` on BridgeInterface "
                 "and VirtualNetwork bridgeInterfaces. Lab prototype for the Service Tenancy design, not for production.\n" % VERSION,
    "LICENSE.md": "Nokia proprietary. Lab use only.\n",
    "SUPPORT.md": "# Support\n\nUnsupported dev build. Reinstall Services v7.0.1 from the built-in catalog to revert.\n",
    "CHANGELOG.md": "# Changelog\n\n## %s\n\n- BridgeDomain and BridgeInterface state is read from the node namespace, so tenant "
                    "resources on Platform nodes report real operational state, alarms and statistics.\n\n"
                    "## v7.0.1-xns2\n\n- Cross-namespace use needs a Tenant (%s) in the Platform namespace: the Interface and VLANs must be "
                    "granted, EVI/VNI/tunnel index must be inside the tenant ranges, and explicit route targets are rejected.\n\n"
                    "## v7.0.1-xns1\n\n- BridgeInterface `spec.interfaceNamespace` (also in VirtualNetwork bridgeInterfaces).\n"
                    "- BridgeDomainDeployment `spec.nodeNamespace`.\n- Node config for those resources is written to the Interface namespace.\n"
                    % (VERSION, TENANCY_GROUP),
}
for name, body in files.items():
    with open(os.path.join(docs, name), "w", newline="\n") as f:
        f.write(body)

with open(os.path.join(SRC, "PROJECT"), "w", newline="\n") as f:
    f.write("builderVersion: v26.8.1\ndomain: eda.nokia.com\nname: eda-apps\nregistry: ghcr.io\nvendor: nokia\n")
print("fork ready:", SRC)

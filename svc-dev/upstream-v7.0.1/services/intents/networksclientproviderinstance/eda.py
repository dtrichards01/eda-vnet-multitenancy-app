#!/usr/bin/env python3
import json

import eda_common as eda
import utils.schema as s
from utils.log import log_msg

from services.api.v2.pysrc.networksclientproviderinstance import NetworksClientProviderInstance

APP_KEY = 'eda.nokia.com/app'
APP_NAME = 'networksclientprovider'
APP_GROUP_KEY = 'eda.nokia.com/app-group'
APP_GROUP = 'app-services'
GEO_RED_ACTIVE_ONLY_KEY = 'eda.nokia.com/active-only'

NETWORK_PROVIDER_CLUSTER_ROLE_NAME = 'networksclientprovider-cluster-role'
CONTAINER_NAME = 'networksclientprovider'

SERVICE_ACCOUNT_SCHEMA = eda.Schema(group='', version='v1', kind='ServiceAccount')
CLUSTER_ROLE_BINDING_SCHEMA = eda.Schema(
    group='rbac.authorization.k8s.io', version='v1', kind='ClusterRoleBinding'
)

_DEPL_SPEC_TEMPLATE = {
    'replicas': 1,
    'selector': {
        'matchLabels': {APP_KEY: APP_NAME},
    },
    'strategy': {
        'rollingUpdate': {'maxSurge': 0, 'maxUnavailable': 1},
        'type': 'RollingUpdate',
    },
    'template': {
        'metadata': {
            'labels': {
                APP_KEY: APP_NAME,
                APP_GROUP_KEY: APP_GROUP,
                GEO_RED_ACTIVE_ONLY_KEY: 'true',
            }
        },
        'spec': {
            'imagePullSecrets': [],
            'containers': [
                {
                    'name': CONTAINER_NAME,
                    'env': [],
                    'resources': {
                        'limits': {'cpu': '1', 'memory': '1Gi'},
                        'requests': {'cpu': '500m', 'memory': '500Mi'},
                    },
                    'volumeMounts': [
                        {
                            'mountPath': '/var/run/eda/tls/internal/client',
                            'name': 'tls',
                        },
                        {
                            'mountPath': '/var/run/eda/tls/internal/trust',
                            'name': 'trustbundle',
                        },
                    ],
                }
            ],
            'volumes': [
                {
                    'name': 'tls',
                    'csi': {
                        'driver': 'csi.cert-manager.io',
                        'readOnly': True,
                        # dns-names is filled in per-instance by create_instance_deployment
                        'volumeAttributes': {
                            'csi.cert-manager.io/issuer-name': 'eda-internal-issuer',
                            'csi.cert-manager.io/duration': '720h',
                            'csi.cert-manager.io/renew-before': '48h',
                            'csi.cert-manager.io/key-algorithm': 'ECDSA',
                        },
                    },
                },
                {
                    'name': 'trustbundle',
                    'configMap': {
                        'defaultMode': 420,
                        'name': 'eda-internal-trust-bundle',
                        'optional': False,
                    },
                },
            ],
        },
    },
}


def _resource_name(cr: NetworksClientProviderInstance) -> str:
    """Derive the per-instance Kubernetes resource name."""
    return f'eda-networksclientprovider-{cr.metadata.name}'


def create_instance_rbac(cr: NetworksClientProviderInstance):
    """Emit a ServiceAccount and ClusterRoleBinding scoped to this instance."""
    resource_name = _resource_name(cr)

    log_msg(f'Creating ServiceAccount: {resource_name}')
    eda.update_cr(
        schema=SERVICE_ACCOUNT_SCHEMA,
        name=resource_name,
        cr={},
    )

    log_msg(f'Creating ClusterRoleBinding: {resource_name}')
    eda.update_cr(
        schema=CLUSTER_ROLE_BINDING_SCHEMA,
        name=resource_name,
        cr={
            'roleRef': {
                'apiGroup': 'rbac.authorization.k8s.io',
                'kind': 'ClusterRole',
                'name': NETWORK_PROVIDER_CLUSTER_ROLE_NAME,
            },
            'subjects': [
                {
                    'kind': 'ServiceAccount',
                    'name': resource_name,
                    'namespace': cr.metadata.namespace,
                }
            ],
        },
    )


def create_instance_deployment(cr: NetworksClientProviderInstance):
    """Emit a Deployment for this instance, targeting spec.namespace."""
    resource_name = _resource_name(cr)
    pod_ns = cr.metadata.namespace
    spec = json.loads(json.dumps(_DEPL_SPEC_TEMPLATE))
    spec['template']['spec']['serviceAccountName'] = resource_name
    spec['template']['spec']['containers'][0]['env'] = [
        {'name': 'PLUGIN_INSTANCE_NAME', 'value': cr.metadata.name},
        {'name': 'PLUGIN_NAMESPACE', 'value': cr.spec.namespace},
        {
            'name': 'NCP_CONFIDENCE_LEVEL_OFFSET',
            'value': str(getattr(cr.spec, 'confidenceLevelOffset', 0) or 0),
        },
        {
            'name': 'POD_NAMESPACE',
            'valueFrom': {'fieldRef': {'fieldPath': 'metadata.namespace'}},
        },
    ]
    # Set per-instance DNS SAN so cert-manager CSI issues a cert tied to this pod's identity.
    dns_names = f'{resource_name}.{pod_ns},{resource_name}.{pod_ns}.svc,{resource_name}.{pod_ns}.svc.cluster.local'
    tls_vol = next(v for v in spec['template']['spec']['volumes'] if v['name'] == 'tls')
    tls_vol['csi']['volumeAttributes']['csi.cert-manager.io/dns-names'] = dns_names
    _inject_container_image(spec)

    log_msg(f'Creating Deployment: {resource_name} (namespace={cr.spec.namespace})')
    eda.update_cr(
        schema=s.DEPLOYMENT_SCHEMA,
        name=resource_name,
        spec=spec,
        labels={
            APP_KEY: APP_NAME,
            APP_GROUP_KEY: APP_GROUP,
            GEO_RED_ACTIVE_ONLY_KEY: 'true',
        },
    )


def _inject_container_image(depl_spec: dict):
    """Resolve the container image from the manifest dependencies."""
    container_image = ''
    secret_name = ''
    manifest = eda.get_metadata()['manifest']
    for dep in manifest['spec']['dependencies']:
        if dep.get('container', {}).get('name', '') == CONTAINER_NAME:
            container_image = dep['container']['image']
            secret_name = dep['container'].get('pullSecret', '')
    if not container_image:
        raise ValueError(
            f"No container dependency named '{CONTAINER_NAME}' found in manifest"
        )
    depl_spec['template']['spec']['containers'][0]['image'] = container_image
    if secret_name:
        depl_spec['template']['spec']['imagePullSecrets'].append({'name': secret_name})


class NetworksClientProviderInstanceHandler:
    def handle_cr(self, cr: NetworksClientProviderInstance):
        create_instance_rbac(cr)
        create_instance_deployment(cr)

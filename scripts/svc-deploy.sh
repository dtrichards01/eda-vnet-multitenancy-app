#!/bin/bash
# Runs on k0r4: copy the dev Services fork into the toolbox pod and edabuilder-deploy it in-cluster.
# Reuses eda-api's HTTPS proxy (not printed) so the build can resolve ghcr.io images.
# Usage: svc-deploy.sh /tmp/svc-xns.tgz
set -e
TGZ=${1:-/tmp/svc-xns.tgz}
NS=eda-system
POD=$(kubectl get pod -n $NS -o name | grep eda-toolbox | head -1 | cut -d/ -f2)
echo "toolbox: $POD"
PROXY=$(kubectl get deploy eda-api -n $NS -o jsonpath='{.spec.template.spec.containers[0].env[?(@.name=="HTTPS_PROXY")].value}')
[ -n "$PROXY" ] && echo "proxy: set" || echo "proxy: none"
NOPROXY="localhost,127.0.0.1,.svc,.cluster.local,.cluster.local.,eda-git,edabuilder-in-cluster-dev-registry,100.124.186.55,10.0.0.0/8"
kubectl exec -n $NS "$POD" -- sh -c 'rm -rf /tmp/svc-xns && mkdir -p /tmp/svc-xns'
kubectl cp "$TGZ" "$NS/$POD:/tmp/svc-xns.tgz"
kubectl exec -n $NS "$POD" -- env HTTPS_PROXY="$PROXY" https_proxy="$PROXY" NO_PROXY="$NOPROXY" no_proxy="$NOPROXY" sh -c '
set -e
cd /tmp/svc-xns && tar -xzf /tmp/svc-xns.tgz
git config --global user.email "nokia@local"
git config --global user.name "nokia"
/eda/tools/edabuilder deploy --app "manifest=services/manifest.yaml,context=." --skip-generate 2>&1 | grep -vE "INFO building:" | tail -40
'
kubectl get appinstallers -n $NS --sort-by=.metadata.creationTimestamp | tail -3

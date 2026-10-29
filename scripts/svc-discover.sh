#!/bin/bash
# Discovery for the dev Services App fork (read-only).
G=https://100.124.186.55/core/httpproxy/v1/gogs/api/v1/repos/eda/apps
echo "== installed services app"
kubectl get apps.appstore.eda.nokia.com -A 2>/dev/null | grep -iE 'services|NAME' || kubectl get appinstallers -A
kubectl get pods -n eda-system | grep -E 'toolbox|eda-ce|dev-registry'
echo "== gogs branches"
curl -sk -u eda:eda "$G/branches" | tr ',' '\n' | grep -E '"name"' | head -30
echo "== services tree on branch"
curl -sk -u eda:eda "$G/contents/services?ref=app/services.eda.nokia.com" | tr ',' '\n' | grep '"name"'
echo "== bridgeinterface intents"
curl -sk -u eda:eda "$G/contents/services/intents/bridgeinterface?ref=app/services.eda.nokia.com" | tr ',' '\n' | grep '"name"'
echo "== last commit"
curl -sk -u eda:eda "$G/commits/app/services.eda.nokia.com" | head -c 600; echo
echo "== toolbox edabuilder"
kubectl exec -n eda-system deploy/eda-toolbox -- /eda/tools/edabuilder version 2>&1 | head -5
echo "== old July clone"
ls -d ~/eda-26-4-3/apps 2>/dev/null; ls ~ | head -40

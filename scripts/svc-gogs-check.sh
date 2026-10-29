#!/bin/bash
# Read-only check of the in-cluster Gogs apps repo from the toolbox pod.
kubectl exec -n eda-system deploy/eda-toolbox -- sh -c '
G=http://eda-git:3000/api/v1/repos/eda/apps
echo "== branches"; curl -s -m 20 -u eda:eda -w "\nHTTP:%{http_code}\n" "$G/branches" | tr "," "\n" | grep -E "\"name\"|HTTP" | head -40
echo "== services/intents"; curl -s -m 20 -u eda:eda "$G/contents/services/intents?ref=app/services.eda.nokia.com" | tr "," "\n" | grep "\"name\"" | tr "\n" " "; echo
echo "== services/intents/bridgeinterface"; curl -s -m 20 -u eda:eda "$G/contents/services/intents/bridgeinterface?ref=app/services.eda.nokia.com" | tr "," "\n" | grep "\"name\"" | tr "\n" " "; echo
echo "== commit"; curl -s -m 20 -u eda:eda "$G/commits/app/services.eda.nokia.com" | head -c 400; echo
'
echo "== installed app versions"
kubectl get apps -A 2>/dev/null | grep -i services || kubectl api-resources | grep -i appstore

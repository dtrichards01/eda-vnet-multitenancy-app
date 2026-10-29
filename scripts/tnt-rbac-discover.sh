#!/bin/bash
# Read-only: EDA Role schema, existing roles, user and group API shape.
set -eu
SSH=/tmp/k0r4_key_rbacd
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
export EDA=https://100.124.186.55
KC=$EDA/core/httpproxy/v1/keycloak
KCU=$($K -n eda-system get secret keycloak-admin-secret -o jsonpath='{.data.username}' | base64 -d)
KCP=$($K -n eda-system get secret keycloak-admin-secret -o jsonpath='{.data.password}' | base64 -d)
ADM=$(curl -sk "$KC/realms/master/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=admin-cli \
  --data-urlencode "username=$KCU" --data-urlencode "password=$KCP" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
CID=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients?clientId=eda" | python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["id"])')
CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
TOK=$(curl -sk "$KC/realms/eda/protocol/openid-connect/token" \
  --data-urlencode grant_type=password --data-urlencode client_id=eda \
  --data-urlencode "client_secret=$CSEC" --data-urlencode scope=openid \
  --data-urlencode username=admin --data-urlencode password=admin | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
echo "== Role CRD spec"
$K get crd roles.core.eda.nokia.com -o json | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(json.dumps(d["spec"]["versions"][0]["schema"]["openAPIV3Schema"]["properties"]["spec"], indent=1)[:3500])'
echo "== ClusterRoles"
$K get clusterroles.core.eda.nokia.com -o custom-columns=NAME:.metadata.name --no-headers
echo "== a ClusterRole spec (first non-system)"
R=$($K get clusterroles.core.eda.nokia.com -o jsonpath='{.items[0].metadata.name}' 2>/dev/null || true)
[ -n "$R" ] && $K get clusterroles.core.eda.nokia.com "$R" -o yaml | sed -n '/^spec:/,$p' | head -30
echo "== users / groups API"
for p in /core/access/v1/users /core/access/v1/usergroups; do
  echo "-- GET $p"
  curl -sk -H "Authorization: Bearer $TOK" "$EDA$p" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps(d, indent=1)[:1500])' 2>&1 | head -60
done
REMOTE

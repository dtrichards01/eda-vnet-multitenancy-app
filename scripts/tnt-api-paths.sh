#!/bin/bash
# Lists EDA core API paths matching a pattern, from the API server's OpenAPI documents (read-only).
# Usage: tnt-api-paths.sh [regex]   (default: transaction); tnt-api-paths.sh 'schema:<name regex>' prints schemas
set -eu
PAT=${1:-transaction}
SSH=/tmp/k0r4_key_tntpaths
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "PAT='$PAT' bash -s" << 'REMOTE'
set -eu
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
TOK=$(curl -sk "$KC/realms/eda/protocol/openid-connect/token" --data-urlencode grant_type=password --data-urlencode client_id=eda \
  --data-urlencode "client_secret=$CSEC" --data-urlencode scope=openid --data-urlencode username=admin --data-urlencode password=admin \
  | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')
for doc in /openapi/v3 /openapi/v3/core /core/openapi/v3 /openapi/v3/core/core; do
  code=$(curl -sk -o /tmp/oas.json -w '%{http_code}' -H "Authorization: Bearer $TOK" "$EDA$doc")
  echo "== $doc -> $code"
  [ "$code" = 200 ] || continue
  python3 - "$PAT" << 'PY'
import json, re, sys
d = json.load(open("/tmp/oas.json"))
if "paths" in d and isinstance(d["paths"], dict) and any(k.startswith("/") for k in d["paths"]):
    for p, ops in sorted(d["paths"].items()):
        if re.search(sys.argv[1], p):
            print("  %-70s %s" % (p, ",".join(m.upper() for m in ops if m in ("get", "post", "put", "delete", "patch"))))
            if "{" in sys.argv[1] or "/" in sys.argv[1]:
                for m, op in ops.items():
                    if isinstance(op, dict):
                        print("     %s params=%s" % (m, [(x.get("name"), x.get("in")) for x in op.get("parameters") or []]))
                        print("     body=%s" % json.dumps(op.get("requestBody"))[:400])
                        print("     doc=%s" % (op.get("description") or op.get("summary") or "")[:400])
    if sys.argv[1].startswith("schema:"):
        for n, s in sorted(((d.get("components") or {}).get("schemas") or {}).items()):
            if re.fullmatch(sys.argv[1][7:], n):
                print("  schema %s: %s" % (n, json.dumps(s)[:1500]))
else:
    print("  index:", ", ".join(sorted((d.get("paths") or {}).keys()))[:1500])
PY
done
rm -f /tmp/oas.json
REMOTE

#!/bin/bash
# Read-only: lists EDA user-storage (per-user and shared) for admin and tenant-a, where the UI keeps dashboard designs.
# Usage: tnt-userstore.sh [path] [show-file-path]
set -eu
P=${1:-/}
F=${2:-}
SSH=/tmp/k0r4_key_tntustore
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "P='$P' F='$F' bash -s" << 'REMOTE'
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
export CSEC=$(curl -sk -H "Authorization: Bearer $ADM" "$KC/admin/realms/eda/clients/$CID/client-secret" | python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])')
python3 << 'PY'
import json, os, ssl, urllib.parse, urllib.request, urllib.error
EDA = os.environ["EDA"]; CSEC = os.environ["CSEC"]; P = os.environ["P"]; F = os.environ["F"]
ctx = ssl._create_unverified_context()
def login(user, password):
    data = urllib.parse.urlencode({"grant_type": "password", "client_id": "eda", "client_secret": CSEC,
                                   "scope": "openid", "username": user, "password": password}).encode()
    req = urllib.request.Request(EDA + "/core/httpproxy/v1/keycloak/realms/eda/protocol/openid-connect/token", data=data)
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        return json.loads(r.read().decode()).get("access_token")
def call(tok, path):
    req = urllib.request.Request(EDA + path, headers={"Authorization": "Bearer " + tok})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
for who, pw in (("admin", "admin"), ("tenant-a", "password")):
    tok = login(who, pw)
    for area in ("", "/shared"):
        st, body = call(tok, "/core/user-storage/v2%s/directory?%s" % (area, urllib.parse.urlencode({"path": P})))
        print("== %s %s directory %s: HTTP %s %s" % (who, area or "/user", P, st, body[:900]))
    if F:
        for area in ("", "/shared"):
            st, body = call(tok, "/core/user-storage/v2%s/file?%s" % (area, urllib.parse.urlencode({"path": F})))
            print("== %s %s file %s: HTTP %s %s" % (who, area or "/user", F, st, body[:1500]))
PY
REMOTE

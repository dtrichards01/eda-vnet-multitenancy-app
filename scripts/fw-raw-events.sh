#!/bin/bash
# Read-only: fetch the newest raw system log rows from the FortiGate and Palo Alto
# in clab-pan-d3l, printing only log fields (credentials stay on the remote host).
set -eu
SSH=/tmp/k0r4_key_fwraw
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
K="kubectl --context admin@eda-compute-cluster"
export FW_JSON=$($K -n clab-pan-d3l get firewalls.firewall.eda.labs -o json)
export SEC_JSON=$($K -n clab-pan-d3l get secrets -o json)
python3 - << 'PY'
import base64, http.cookiejar, json, os, ssl, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
secrets = {s["metadata"]["name"]: s.get("data", {}) for s in json.loads(os.environ["SEC_JSON"])["items"]}
dec = lambda v: base64.b64decode(v or "").decode()
for fw in json.loads(os.environ["FW_JSON"])["items"]:
    name, spec = fw["metadata"]["name"], fw["spec"]
    url, sec = spec["management"]["url"].rstrip("/"), secrets.get(spec["management"].get("secretRef", ""), {})
    user, pw = dec(sec.get("username")), dec(sec.get("password"))
    print("==", name, spec["vendor"], "user", user)
    try:
        if spec["vendor"] == "fortinet":
            jar = http.cookiejar.CookieJar()
            op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx), urllib.request.HTTPCookieProcessor(jar))
            op.open(url + "/logincheck", urllib.parse.urlencode({"username": user, "secretkey": pw, "ajax": "1"}).encode(), timeout=10).read()
            tok = next((c.value.strip('"') for c in jar if c.name.startswith("ccsrftoken")), "")
            req = urllib.request.Request(url + "/api/v2/log/memory/event/system?rows=8", headers={"X-CSRFTOKEN": tok})
            rows = json.loads(op.open(req, timeout=10).read()).get("results", [])
            for r in rows[:8]:
                print("  ", {k: r.get(k) for k in ("time", "logdesc", "action", "user", "ui", "method", "status", "reason", "subtype", "msg")})
            op.open(url + "/logout", timeout=10).read()
        else:
            q = lambda p: urllib.request.urlopen(url + "/api/?" + urllib.parse.urlencode(p), context=ctx, timeout=15).read().decode()
            key = ET.fromstring(q({"type": "keygen", "user": user, "password": pw})).findtext(".//key")
            import time
            body = q({"type": "log", "log-type": "system", "nlogs": "8", "key": key})
            job = ET.fromstring(body).findtext(".//job")
            for _ in range(10):
                time.sleep(0.5)
                body = q({"type": "log", "action": "get", "job-id": job, "key": key})
                if "<entry" in body: break
            for e in ET.fromstring(body).iter("entry"):
                print("  ", {k: e.findtext(k) for k in ("receive_time", "subtype", "eventid", "severity", "object", "opaque")})
    except Exception as exc:
        print("   error", type(exc).__name__, str(exc)[:200])
PY
REMOTE

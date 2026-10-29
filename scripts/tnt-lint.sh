#!/bin/bash
# Syntax checks for the Service Tenancy app and the fork's tenancy module.
set -eu
cd /mnt/c/Users/darrenri/Projects/EDA-vnet-multitenancy-app
python3 -m py_compile tenancy/intents/tenant/config_intent.py svc-dev/tenancy.py
python3 - << 'PY'
import glob, json, yaml
for p in glob.glob("tenancy/openapiv3/*.json"):
    json.load(open(p))
for p in ["tenancy/manifest.yaml"] + glob.glob("tenancy/crds/*.yaml"):
    yaml.safe_load(open(p))
print("syntax ok")
PY

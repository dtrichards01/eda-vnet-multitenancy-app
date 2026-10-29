#!/bin/bash
# Find the installed Services App version and image (read-only).
kubectl get crd bridgeinterfaces.services.eda.nokia.com -o jsonpath='{.metadata.labels}{"\n"}{.metadata.annotations}{"\n"}' 2>/dev/null | head -c 800; echo
kubectl get manifests -A 2>/dev/null | grep -i services
kubectl api-resources 2>/dev/null | grep -iE '^manifests|appinstall|installedapp'
kubectl get appinstallers -n eda-system --sort-by=.metadata.creationTimestamp -o custom-columns=NAME:.metadata.name,CREATED:.metadata.creationTimestamp,APPS:.spec.apps[*].appId,VER:.spec.apps[*].version.value

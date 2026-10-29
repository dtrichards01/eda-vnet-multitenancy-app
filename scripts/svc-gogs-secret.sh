#!/bin/bash
# List Gogs-related secret names and their keys (values are not printed).
for s in $(kubectl get secrets -n eda-system -o name | grep -iE 'git|gogs'); do
  echo "$s: $(kubectl get "$s" -n eda-system -o jsonpath='{.data}' | tr ',' '\n' | cut -d: -f1 | tr -d '{"' | tr '\n' ' ')"
done
kubectl get deploy -n eda-system -o name | grep -iE 'git'
kubectl get deploy eda-git -n eda-system -o jsonpath='{range .spec.template.spec.containers[*].env[*]}{.name}{"="}{.valueFrom.secretKeyRef.name}{"/"}{.valueFrom.secretKeyRef.key}{"\n"}{end}' 2>/dev/null

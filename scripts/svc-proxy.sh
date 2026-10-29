#!/bin/bash
# Show the proxy env used by eda-api (read-only), to reuse for edabuilder in the toolbox pod.
kubectl get deploy eda-api -n eda-system -o yaml | grep -iA1 'name: .*_proxy' | grep -v '^--'

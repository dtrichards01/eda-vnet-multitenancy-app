#!/bin/bash
# Read-only status of the dev Services install.
AI=$(kubectl get appinstallers -n eda-system --sort-by=.metadata.creationTimestamp -o name | tail -1)
echo "== $AI"
kubectl get "$AI" -n eda-system -o yaml | sed -n '/^spec:/,$p' | head -30
echo "== catalogs / registries"
kubectl get catalogs,registries -n eda-system
echo "== manifest"
kubectl get manifest services.eda.nokia.com -n eda-system -o jsonpath='{.metadata.annotations.appstore\.eda\.nokia\.com/version-value}{"  "}{.spec.image}{"\n"}'
echo "== crd has interfaceNamespace: $(kubectl get crd bridgeinterfaces.services.eda.nokia.com -o yaml | grep -c interfaceNamespace)"
echo "== appstore pods"
kubectl get pods -n eda-system | grep -iE 'appstore|asvr'

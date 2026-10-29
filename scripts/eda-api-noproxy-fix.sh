#!/bin/bash
# Re-apply the 2026-09-03 fix (EDA skill golden rule 14): eda-api fetches its Keycloak admin token from
# eda-keycloak.eda-system.svc.cluster.local. (trailing dot), which Go does not match against NO_PROXY=.cluster.local,
# so it goes through the corporate proxy and times out (GetAdminTokenFailed). Appends the missing suffixes.
set -eu
SSH=/tmp/k0r4_key_npx
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
CUR=$($K -n eda-system get deploy eda-api -o jsonpath='{.spec.template.spec.containers[?(@.name=="eda-api")].env[?(@.name=="NO_PROXY")].value}')
NEW=$CUR
for s in .cluster.local. .svc. .local. eda-keycloak.eda-system.svc.cluster.local.; do
  case ",$NEW," in *",$s,"*) ;; *) NEW="$NEW,$s" ;; esac
done
if [ "$NEW" = "$CUR" ]; then
  echo "NO_PROXY already has the suffixes"
else
  $K -n eda-system set env deploy/eda-api -c eda-api NO_PROXY="$NEW" no_proxy="$NEW"
  $K -n eda-system rollout status deploy/eda-api --timeout=300s
fi
$K -n eda-system get deploy eda-api -o jsonpath='{.spec.template.spec.containers[?(@.name=="eda-api")].env[?(@.name=="NO_PROXY")].value}'; echo
REMOTE

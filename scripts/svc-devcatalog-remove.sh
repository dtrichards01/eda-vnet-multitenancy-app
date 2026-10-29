#!/bin/bash
# Remove every services.eda.nokia.com entry from the in-cluster edabuilder dev catalog (Gogs eda/dev-catalog).
# Uses the dev catalog's own credential (Catalog authSecretRef git-secret); values are never printed.
set -eu
SSH=/tmp/k0r4_key_svc
cp /mnt/c/Users/darrenri/.ssh/id_rsa "$SSH"
chmod 600 "$SSH"
trap 'rm -f "$SSH"' EXIT
ssh -i "$SSH" -o StrictHostKeyChecking=accept-new nokia@100.124.186.51 "bash -s" << 'REMOTE'
set -eu
K="kubectl --context admin@eda-compute-cluster"
echo "git-secret keys: $($K -n eda-system get secret git-secret -o jsonpath='{.data}' | tr ',' '\n' | cut -d: -f1 | tr -d '{"' | tr '\n' ' ')"
U=$($K -n eda-system get secret git-secret -o jsonpath='{.data.username}' | base64 -d)
P=$($K -n eda-system get secret git-secret -o jsonpath='{.data.password}' | base64 -d)
[ -n "$U" ] && [ -n "$P" ] || { echo "git-secret has no username/password"; exit 1; }
$K -n eda-system exec -i deploy/eda-toolbox -- env GU="$U" GP="$P" sh -s << 'POD'
set -e
export GIT_TERMINAL_PROMPT=0
ASK=/tmp/.ask-$$
printf '#!/bin/sh\ncase "$1" in Username*) echo "$GU";; *) echo "$GP";; esac\n' > $ASK
chmod 700 $ASK
export GIT_ASKPASS=$ASK
trap 'rm -f $ASK; rm -rf /tmp/dev-catalog' EXIT
rm -rf /tmp/dev-catalog
git clone -q http://eda-git:3000/eda/dev-catalog.git /tmp/dev-catalog
cd /tmp/dev-catalog
echo "== before"; find . -path ./.git -prune -o -type d -print | grep -i services || true
paths=$(find . -path ./.git -prune -o -type d -name "services.eda.nokia.com" -print)
if [ -n "$paths" ]; then
  git rm -rq $paths
  git -c user.name=nokia -c user.email=nokia@local commit -qm "Remove dev Services builds (v6.0.2-dci-fix1, v7.0.1-xns1)"
  git push -q origin HEAD
fi
for t in $(git tag -l | grep -i "services.eda.nokia.com" || true); do git push -q origin ":refs/tags/$t"; done
echo "== after"; find . -path ./.git -prune -o -type d -print | grep -i services || echo "no services entries"
git ls-remote --tags origin | grep -i services || echo "no services tags"
POD
$K -n eda-system annotate catalog edabuilder-in-cluster-dev-catalog eda.nokia.com/refresh=svc-$(date +%s) --overwrite
REMOTE

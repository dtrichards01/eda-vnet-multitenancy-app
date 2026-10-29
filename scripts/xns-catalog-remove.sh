#!/bin/bash
# Remove the throwaway xnstest app and its tag from private-catalog-eda.
set -eu
cd /tmp/xns-catalog-pub
git fetch -q origin
git checkout -q -B main origin/main
git rm -rq apps/xnstest.eda.labs
git commit -qm 'Remove throwaway app xnstest.eda.labs'
git push -q origin main
git push -q origin :refs/tags/apps/xnstest.eda.labs/v0.1.0
git log --oneline -2
echo "remaining xnstest tags: $(git ls-remote --tags origin 'apps/xnstest*' | wc -l)"

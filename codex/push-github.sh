#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
url=https://github.com/phucsun/longhoziron_agentic.git
if [ ! -e .git ]; then git init -b main; fi
if ! git remote get-url origin >/dev/null 2>&1; then git remote add origin "$url"; fi
[ "$(git remote get-url --push origin)" = "$url" ] || { echo 'origin khác địa chỉ yêu cầu'; exit 1; }
[ "$(git symbolic-ref --short HEAD)" = main ] || exit 1
git lfs install --local
git add -A
git show :research/round_04/supporting/parser_pilot/data/musique_test.json | git lfs pointer --check --stdin
if ! git diff --cached --quiet; then git commit -m "Initial LongHorizonAI research snapshot"; fi
git push -u origin main

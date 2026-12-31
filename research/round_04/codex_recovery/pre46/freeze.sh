#!/bin/bash
# Produce once from repo root. Refuse to replace a lock.
set -euo pipefail
R=research/round_04
C=$R/codex_recovery
P=$C/pre46
S=$R/supporting/stratus/src
A=/tmp/lhai45/a/lab
set -C
{
 find "$S/src/stratus" -type f \( -name '*.py' -o -name '*.yaml' -o -name '*.yml' -o -name '*.txt' -o -name '*.json' \)
 find "$C/live18/data" -type f
 find "$C"/{effect23,official21,live18,unified20,audit19} -maxdepth 1 -name '*.py'
 printf '%s\n' "$C"/effect23/list_keys.json "$C"/pre45/helm "$S"/{uv.lock,pyproject.toml} "$P"/{*.py,*.sh,*.yaml,protocol.md,tasks.txt,images.txt}
 find "$A/aiopslab" -type f \( -name '*.py' -o -name '*.yml' -o -name '*.yaml' \) ! -path '*/data/results/*'
 find /tmp/lhai-stratus44/aiopslab-run/aiopslab-applications/socialNetwork/helm-chart "$A/aiopslab-applications" -type f \( -name '*.yaml' -o -name '*.yml' -o -name '*.tgz' -o -name '*.tpl' -o -name '*.lua' -o -name '*.sh' \)
} | LC_ALL=C sort -u | tr '\n' '\0' | xargs -0 sha256sum > "$P/freeze.sha256"

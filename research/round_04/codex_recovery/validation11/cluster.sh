#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for c in docker kubectl kind; do command -v "$c"; done
docker info --format '{{.ServerVersion}}'
P="${PYTHON_STRATUS:-$HOME/anaconda3/bin/python3}"
"$P" -I -B -c 'import yaml,pydantic'
run=$(mktemp -d "$PWD/live.XXXXXXXX")
name="lhai-$(uuidgen | tr 'A-Z' 'a-z' | cut -c1-10)"
export KUBECONFIG="$run/isolated.yaml"
echo "$name" > "$run/name"
kind create cluster --name "$name" --kubeconfig "$KUBECONFIG" --wait 120s
test "$(kubectl --kubeconfig "$KUBECONFIG" config current-context)" = "kind-$name"
"$P" -I -B smoke.py "$run" | tee "$run/results.jsonl"

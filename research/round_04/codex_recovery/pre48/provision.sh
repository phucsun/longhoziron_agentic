#!/bin/bash
set -euo pipefail
umask 077
D=$PWD
P=$D/research/round_04/codex_recovery/pre46
S=$D/.runtime48
Q=$D/research/round_04/codex_recovery/pre48
B=$D/.pilot48
export PATH=$D/.venv-pc17/official21/linux-amd64:$D/.venv-pc17/agent19/stratus/.venv/bin:$PATH
export PYTHONPATH=$Q:$P:$S:/tmp/lhai45/a/lab OTEL_SDK_DISABLED=true LITELLM_LOCAL_MODEL_COST_MAP=True
export STRATUS_BATCH_LEDGER=$B/batch.db
status(){ python -B -c 'from stratus.runtime_guardrails import PilotBatch;print(PilotBatch.status())'; }
if [[ $1 == status ]]; then python -B "$Q/usage48.py"; exit; fi
sha256sum -c --quiet "$P/freeze.sha256"
sha256sum -c --quiet "$Q/overlay.sha256"
sha256sum -c --quiet "$Q/../pre47/paid.sha256"
sha256sum -c --quiet "$Q/record.sha256"
sha256sum -c --quiet "$Q/provision.sha256"
case "$1" in
 check) bash -n "$Q/launch.sh"; echo 'source + runtime hashes OK'; exit;;
 first|rest) ;;
 *) exit 2;;
esac
[[ ${PILOT48_AUTHORIZED:-} == YES ]]
[[ $(date -u +%Y%m%d) < 20270114 ]]
key=unused
unset PILOT48_KEY OPENAI_API_KEY STRATUS_MOCK_RETRY45
if [[ $1 == first && ! -e $B ]]; then
 mkdir "$B"
 cp -n "$D/.pilot47/batch.db" "$B/batch.db"
 cmp "$D/.pilot47/batch.db" "$B/batch.db"
fi
python -B -c 'from stratus.runtime_guardrails import PilotBatch as P
with P._db() as c:
 assert c.execute("SELECT count(*), sum(nano) FROM calls WHERE episode=?",("official-original",)).fetchone()==(32,37990000)'
exec 9>"$B/lock"
flock -n 9
status
run_one() (
 scenario=$1
 mode=$2
 id=r48-$scenario-$mode
 d=$B/$id
 if [[ -s $d/evaluator.json && -s $d/terminal.json ]] && grep -q '"exit": 0' "$d/terminal.json"; then python -B "$Q/record.py" "$d" check; echo "skip $id"; exit; fi
 reuse=0
 if test -e "$d"; then
   test ! -e "$d/episode.log"
   test ! -e "$d/lab"
   test -f "$d/pull.log"
   test -z "$(ls -A "$d/out")"
   python -B - "$d" "$id" <<'PYTHON'
from stratus.runtime_guardrails import PilotBatch
from pathlib import Path
import sys,json
d=Path(sys.argv[1])
r=json.loads((d/'terminal.json').read_text())
assert r['session'] is None and r['exit']==123 and r['reason']=='infrastructure_error'
assert sys.argv[2] not in PilotBatch.status()['episodes']
assert 'TLS handshake timeout' in (d/'pull.log').read_text()
PYTHON
   mkdir "$d/provisioning-1"
   cp "$d/terminal.json" "$d/audit.sha256" "$d/pull.log" "$d/provisioning-1/"
   reuse=1
 fi
 python -B -c 'from stratus.runtime_guardrails import PilotBatch as P; s=P.status();assert s["remaining_nano_usd"]>=P.maximum and all(t=="usage" for t,n,c in s["by_state_count_nano_usd"])'
 if [[ $reuse == 0 ]]; then mkdir "$d"; fi
 terminal(){
    rc=$?
    if [[ -n ${pid:-} ]]; then kill "$pid" 2>/dev/null || true; fi
    python -B "$Q/record.py" "$d" "$rc"
    if [[ $rc == 0 ]]; then python -B "$Q/record.py" "$d" check || exit 1; fi
 }
 trap terminal EXIT
 n=stratus48-$id
 export KUBECONFIG=$d/config
 if [[ $reuse == 0 ]]; then
 mkdir "$d/audit" "$d/storage" "$d/.kube" "$d/bin" "$d/out"
 n=stratus48-$id
 cp "$P/audit-policy.yaml" "$d/"
 sed "s@/tmp/lhai45/a@$d@g;s/stratus45-a/$n/" "$P/kind.yaml" >"$d/kind.yaml"
 export KUBECONFIG=$d/config
 kind create cluster --name "$n" --config "$d/kind.yaml" --kubeconfig "$d/config"
 fi
 test "$(kubectl config current-context)" = kind-$n
 docker exec "$n-control-plane" mkdir -p /run/udev
 export n
 xargs -P4 -n1 bash -c 'for delay in 0 5 15 30; do sleep "$delay"; if docker exec "$n-control-plane" crictl pull "$1"; then exit 0; fi; done; exit 1' _ < "$P/images.txt" >> "$d/pull.log" 2>&1
 docker exec "$n-control-plane" crictl images -o json >"$d/images.json"
 ln -s "$d/config" "$d/.kube/config"
 mkdir "$d/lab"
 tar -C /tmp/lhai45/a/lab --exclude=./trace_output --exclude=./aiopslab/data/results --exclude=__pycache__ -cf - . | tar -C "$d/lab" -xf -
 mkdir -p "$d/lab/aiopslab/data/results"
 export HOME=$d HELM45=$D/.venv-pc17/official21/linux-amd64/helm
 install -m 700 "$P/../pre45/helm" "$d/bin/helm"
 export PATH=$d/bin:$PATH PYTHONPATH=$Q:$P:$S:$d/lab CREWAI_STORAGE_DIR=$d/storage
 export BENCHMARK=AIOpsLab TASK_NAME=k8s_target_port-misconfig-mitigation-1 STRATUS_NAMESPACE=test-social-network
 export STRATUS_AUDIT_ACTOR=system:serviceaccount:test-social-network:agent46 STRATUS_DEDICATED_WRITER=1 STRATUS_AUDIT_LOG_PATH=$d/out/feed
 export STRATUS_MERGE_PRINCIPAL=system:serviceaccount:test-social-network:external46 STRATUS_LITERAL_MERGE=0 PILOT_SCENARIO=$scenario PILOT_OUTPUT=$d/out STRATUS_EPISODE_ID=$id
 if [[ $scenario != official ]]; then export STRATUS_LITERAL_MERGE=1; fi
 export RUN_MODE=VALIDATION_RETRY MAX_RETRY_ATTEMPTS=2 SLEEP_BETWEEN_RETRIES=10 VALIDATION_WAIT_TIME=8
 for x in AGENTS TOOLS; do
   export PROVIDER_$x=openai MODEL_$x=gpt-4.1-mini-2025-04-14 URL_$x=https://api.openai.com/v1 MAX_TOKENS_$x=2048 SEED_$x=10 TEMPERATURE_$x=0 TOP_P_$x=0.95
 done
 cd "$d/lab"
 docker exec "$n-control-plane" tail -n0 -F /var/log/kubernetes/audit-readable.log >"$d/out/feed" &
 pid=$!

 timeout -k 15s 920s python -B -u "$Q/secure.py" run --output-dir "$d/out" --max-retries 2 --max-tokens 300000 --max-usd 2 --max-runtime-sec 900 --recovery-mode "$mode" >"$d/episode.log" 2>&1
 sleep 2
 test -s "$d/out/feed"
 test -s "$d/out/llm_requests.jsonl"
 grep -q POD_RBAC_VERIFIED "$d/episode.log"
 python -B - "$d" <<'PY'
import sys,json,re
from pathlib import Path
from stratus.runtime_guardrails import PilotBatch
d=Path(sys.argv[1])
sid=re.search(r'Session ID: ([\w-]+)',(d/'episode.log').read_text())[1]
r=json.loads(next((d/'lab/aiopslab/data/results').glob(sid+'*.json')).read_text())
assert r['session_id']==sid and type(r['results']['success']) is bool
assert all(t=='usage' for t,n,c in PilotBatch.status()['by_state_count_nano_usd'])
(d/'result.tmp').write_text(json.dumps(r))
(d/'result.tmp').rename(d/'evaluator.json')
print(sid,r['results'])
PY
 docker stop "$n-control-plane"
 status
)
if [[ $1 == first ]]; then
 run_one official original
 run_one official ours
else
 test -s "$B/r48-official-original/evaluator.json" && test -s "$B/r48-official-ours/evaluator.json"
 for arm in original ours; do python -B "$Q/record.py" "$B/r48-official-$arm" check; done
 test "${PILOT48_REVIEWED:-}" = YES
 for s in independent same aba; do run_one "$s" original; run_one "$s" ours; done
fi

#!/bin/bash
# episode.sh ARM SCENARIO OUTDIR [mock|stub]   Free: scripted LLM, no paid API. Restores the Service afterwards.
# paid (added after the six rehearsals, never executed): refuses unless PILOT53_AUTHORIZED=YES, PILOT53_KEY and an existing
# shared STRATUS_BATCH_LEDGER made by new_ledger.py are given. The refusal happens before the cluster is touched.
set -uo pipefail
if [ "${4:-mock}" = paid ]; then [ "${PILOT53_AUTHORIZED:-}" = YES ] && [ -n "${PILOT53_KEY:-}" ] && [ -f "${STRATUS_BATCH_LEDGER:-/nonexistent}" ] && [ "$2" = official ] && [ ! -e "$3" ] || { echo 'paid run is not authorized'; exit 3; }; fi
HERE=$(cd "$(dirname "$0")" && pwd); R=/home/tasdus_117/projects/longhoziron_agentic; O=$3; mkdir -p $O; export KUBECONFIG=$R/.pilot51/kubeconfig OTEL_SDK_DISABLED=true PYTHONDONTWRITEBYTECODE=1 CREWAI_STORAGE_DIR=$O/storage LITELLM_LOCAL_MODEL_COST_MAP=True
unset OPENAI_API_KEY; PY=$R/.venv-pc17/agent19/stratus/.venv/bin/python; N=stratus51-control-plane; K="kubectl -n socialnetwork"
export PATH=$R/.venv-pc17/agent19/stratus/.venv/bin:$PATH
[ "$(kubectl config current-context)" = kind-stratus51 ] || exit 2
$K get svc user-service -o json > $O/service.before.json
# identical starting object for every episode: pinned affinity fields used by the controlled responder
$K patch svc user-service --type=merge -p '{"spec":{"internalTrafficPolicy":"Cluster","sessionAffinity":"ClientIP","sessionAffinityConfig":{"clientIP":{"timeoutSeconds":600}},"ports":[{"port":9090,"targetPort":9090}]}}' >/dev/null
docker exec $N stat -c %s /var/log/audit53/audit.log > $O/audit.offset
docker exec -i $N sh -c "cat > /tmp/probe53.sh" < $HERE/probe.sh
docker exec $N bash /tmp/probe53.sh $($K get svc nginx-thrift -o jsonpath='{.spec.clusterIP}') $($K get svc user-service -o jsonpath='{.spec.clusterIP}') > $O/probe.psv & P=$!
mkdir -p $O/home/.kube; ln -sf $KUBECONFIG $O/home/.kube/config   # as in the production launcher
T=${4:-mock}
if [ $T = stub ]; then export STRATUS_BATCH_LEDGER=$O/rehearsal_ledger.db; $PY $HERE/new_ledger.py $STRATUS_BATCH_LEDGER || exit 4; fi
sleep 3; HOME=$O/home timeout -k 15 920 $PY -u $HERE/crew53.py $1 $2 $O $T > $O/episode.log 2>&1; rc=$?; echo $rc > $O/exit
sleep 6; docker exec $N pkill -f probe53.sh; wait $P 2>/dev/null
docker exec $N sh -c "tail -c +$(($(cat $O/audit.offset)+1)) /var/log/audit53/audit.log | grep -E '\"namespace\":\"socialnetwork\"' | grep -E 'user-service'" > $O/audit.jsonl
S=$(grep -o 'Session ID: [a-f0-9-]*' $O/episode.log | head -1 | cut -d' ' -f3); mkdir -p $O/lab/aiopslab/data/results; cp $R/.pilot53/lab/aiopslab/data/results/${S}_*.json $O/lab/aiopslab/data/results/ 2>/dev/null
(cd $HERE && $PY $HERE/../../pre48/terminal.py $O $rc) | cut -c1-300
$PY - <<P
import sys,os; sys.path.insert(0,'$HERE'); import pilot46; pilot46.cleanup_rbac()
P
$K patch svc user-service --type=json -p '[{"op":"replace","path":"/spec/sessionAffinity","value":"None"},{"op":"remove","path":"/spec/sessionAffinityConfig"},{"op":"replace","path":"/spec/internalTrafficPolicy","value":"Cluster"},{"op":"replace","path":"/spec/ports/0/targetPort","value":9090}]' >/dev/null
$K get svc user-service -o json > $O/service.after.json
$PY -c "
import json;a,b=(json.load(open('$O/service.%s.json'%x))['spec'] for x in('before','after'));print('service spec restored:',a==b)"

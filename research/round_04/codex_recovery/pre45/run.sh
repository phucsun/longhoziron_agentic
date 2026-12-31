set -eu
D=$PWD
A=$D/research/round_04/codex_recovery/pre45
s=$D/research/round_04/supporting/stratus/src/src
d=/tmp/lhai45/$1
export KUBECONFIG=$d/config
test "$(kubectl config current-context)" = kind-stratus45-$1
export PATH=$D/.venv-pc17/official21/linux-amd64:$D/.venv-pc17/agent19/stratus/.venv/bin:$PATH
if ! test -d "$d/lab"; then
cp -r /tmp/lhai-stratus44/aiopslab-run "$d/lab"
python3 "$A/observer.py" "$d/lab"
fi
export PYTHONPATH=$s:$d/lab CREWAI_STORAGE_DIR=$d/storage BENCHMARK=AIOpsLab TASK_NAME=k8s_target_port-misconfig-mitigation-1 STRATUS_NAMESPACE=test-social-network
export STRATUS_AUDIT_LOG_PATH=$d/$3/feed STRATUS_AUDIT_ACTOR=kubernetes-admin RUN_MODE=VALIDATION_RETRY MAX_RETRY_ATTEMPTS=2 SLEEP_BETWEEN_RETRIES=10 VALIDATION_WAIT_TIME=8 STRATUS_MOCK_RETRY45=1
export PROVIDER_AGENTS=mock PROVIDER_TOOLS=mock MODEL_AGENTS=no-network MODEL_TOOLS=no-network API_KEY_AGENTS=mock API_KEY_TOOLS=mock
export HOME=$d HELM45=$D/.venv-pc17/official21/linux-amd64/helm
mkdir -p "$HOME/.kube" "$d/bin"
test -e "$HOME/.kube/config" || ln -s "$d/config" "$HOME/.kube/config"
install -m 700 "$A/helm" "$d/bin/helm"
export PATH=$d/bin:$PATH
cd "$d/lab"
mkdir "$d/$3"
docker exec stratus45-$1-control-plane tail -n0 -F /var/log/kubernetes/audit-readable.log >"$d/$3/feed" &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
python -u -m stratus.main --mock-llm --mock-command-file /tmp/lhai-stratus44/mock-command.txt --output-dir "$d/$3" --max-retries 2 --max-tokens 50000 --max-usd 0 --max-runtime-sec 900 --recovery-mode "$2" >"$d/$3.log" 2>&1

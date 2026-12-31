set -eu
test "$(kubectl config current-context)" = kind-stratus45-a
umask 077
mkdir "$1"
docker exec stratus45-a-control-plane tail -n0 -F /var/log/kubernetes/audit-readable.log >"$1/feed" &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
python -B research/round_04/codex_recovery/pre46/live.py "$1" >"$1/log" 2>&1
sleep 2

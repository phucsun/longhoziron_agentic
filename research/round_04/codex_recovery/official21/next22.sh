#!/usr/bin/env bash
# From the repo root, run a single fresh, dedicated cluster. Refuse reuse.
set -euC
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../../../.venv-pc17/official21"
[[ "$1" =~ ^([3-9]|1[0-3])$ ]]
letters=ghijklmnopqr
key=${letters:$1-2:1}
cluster="stratus21$key"
export KUBECONFIG="$PWD/$key.kube"
[[ ! -e "$KUBECONFIG" && ! -e "originaltask$1" && ! -e "$key.log" ]]
test "$(cat /proc/sys/fs/inotify/max_user_instances)" = 1024
test "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -gt 5000000
! ss -lnt | grep -qE ':(11460|16686) ' || exit 3
curl.exe -fsS --noproxy '*' http://127.0.0.1:11459/api/tags | grep -q 56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90
kind create cluster --name "$cluster" --config lab/kind/kind-config-x86.yaml --kubeconfig "$KUBECONFIG" --retain >"$key.log" 2>&1
test "$(kubectl config current-context)" = "kind-$cluster"
kubectl wait nodes --all --for=condition=Ready --timeout=180s
kubectl create ns observe
kubectl apply -f operator.yaml >"storage-$key.log"
if [[ "$1" = 3 || "$1" = 10 || "$1" = 11 ]]; then
  xargs -P3 -n1 docker exec "$cluster-worker" crictl pull <images.txt >"preload-$key.log" 2>&1 || echo "preload incomplete"
fi
exec bash "$here/series22.sh" "$1"

set -euC
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../../../.venv-pc17/official21"
base=$PWD
export KUBECONFIG="$base/script22.kube"
test "$(kubectl config current-context)" = kind-stratus21script22
kubectl wait nodes --all --for=condition=Ready --timeout=150s
img=$(docker exec stratus21script22-worker crictl images -o json | python3 -c 'import json,sys;print(next(tag for i in json.load(sys.stdin)["images"] for tag in i["repoTags"] if "/pause:" in tag))')
mkdir script22
cd script22
for rep in 1 2 3; do
  for mode in create apply; do
    arms="original ours"
    if [[ "$mode" = apply ]]; then arms="ours original"; fi
    for arm in $arms; do
      name=s22-$arm-$mode-$rep
      mkdir "$name"
      cd "$name"
      echo "$(date -u) $name"
      env -i KUBECONFIG="$KUBECONFIG" HOME="$PWD" PATH="$PATH" TIKTOKEN_CACHE_DIR="$base/original05/token-cache" OTEL_SDK_DISABLED=true LITELLM_LOCAL_MODEL_COST_MAP=True DO_NOT_TRACK=1 HF_HUB_OFFLINE=1 PYTHON_DOTENV_DISABLED=1 "$base/../agent19/stratus/.venv/bin/python" -B -I -u "$here/scripted22.py" "$arm" "$mode" "$rep" "$img" >raw.log 2>&1
      sha256sum *.json trace.jsonl raw.log >SHA256SUMS
      cd ..
    done
  done
done

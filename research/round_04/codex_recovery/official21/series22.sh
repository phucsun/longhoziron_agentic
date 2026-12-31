set -euC
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../../../.venv-pc17/official21"
base=$PWD
[[ "$1" =~ ^([2-9]|1[0-3])$ ]]
letters=ghijklmnopqr
key=${letters:$1-2:1}
run=originaltask$1
mkdir "$run"
cd "$run"
mkdir -p .kube output
mkdir token-cache
cp "$base/tokens" token-cache/9b5ad71b2ce5302211f9c61530b329a4922fc6a4
ln -s "$base/$key.kube" .kube/config
exec env -i TIKTOKEN_CACHE_DIR="$PWD/token-cache" HOME="$PWD" KUBECONFIG="$base/$key.kube" PATH="$base/linux-amd64:$PATH" WSL_INTEROP="${WSL_INTEROP:-}" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$base/../agent19/stratus/.venv/bin/python" -I -B -u "$here/series22.py" "$1" > raw.log 2>&1

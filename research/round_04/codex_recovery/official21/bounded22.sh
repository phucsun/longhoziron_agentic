set -euC
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../../../.venv-pc17/official21"
base=$PWD
mkdir "$1"
cd "$1"
mkdir -p .kube output
mkdir token-cache
cp "$base/tokens" token-cache/9b5ad71b2ce5302211f9c61530b329a4922fc6a4
ln -s "$base/f.kube" .kube/config
exec env -i TIKTOKEN_CACHE_DIR="$PWD/token-cache" HOME="$PWD" KUBECONFIG="$base/f.kube" PATH="$base/linux-amd64:$PATH" WSL_INTEROP="${WSL_INTEROP:-}" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$base/../agent19/stratus/.venv/bin/python" -I -B -u "$here/bounded22.py" > raw.log 2>&1

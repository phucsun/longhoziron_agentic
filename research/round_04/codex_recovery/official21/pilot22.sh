set -euC
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/../../../../.venv-pc17/official21"
base=$PWD
mkdir "$1"
cd "$1"
mkdir -p .kube output
ln -s "$base/c.kube" .kube/config
exec env -i HOME="$PWD" KUBECONFIG="$base/c.kube" PATH="$base/linux-amd64:$PATH" WSL_INTEROP="${WSL_INTEROP:-}" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$base/../agent19/stratus/.venv/bin/python" -I -B -u "$here/pilot22.py" > raw.log 2>&1

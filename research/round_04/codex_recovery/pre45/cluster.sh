set -euo pipefail
n=stratus45-$1
d=/tmp/lhai45/$1
mkdir "$d"; mkdir "$d/audit"
cp /tmp/lhai-stratus44/audit-policy.yaml "$d/"
sed "s@/tmp/lhai-stratus44@$d@g;s/stratus44-paper1-audit/$n/" /tmp/lhai-stratus44/kind.yaml >"$d/kind.yaml"
kind create cluster --name "$n" --config "$d/kind.yaml" --kubeconfig "$d/config"

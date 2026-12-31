set -eo pipefail
src=stratus44-paper1-audit-control-plane
for img in $(docker exec "$src" crictl images|awk 'NR>1 && !/kindest|registry.k8s/{print $1":"$2}'); do
echo "$img"
docker exec "$src" ctr -n k8s.io images export --local --platform linux/amd64 - "$img" | docker exec -i "stratus45-$1-control-plane" ctr -n k8s.io images import --local --platform linux/amd64 - || echo FAILED
done

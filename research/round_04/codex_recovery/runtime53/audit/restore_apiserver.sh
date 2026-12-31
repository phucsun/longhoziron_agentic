#!/bin/bash
# Return stratus51's API server to the exact pre-#0053 manifest (audit off).
cd "$(dirname "$0")"
docker exec -i stratus51-control-plane sh -c 'umask 077; cat > /etc/kubernetes/audit53/old.yaml && mv /etc/kubernetes/audit53/old.yaml /etc/kubernetes/manifests/kube-apiserver.yaml' < kube-apiserver.before53.yaml

# Run only inside a new private working directory with cached binaries.
set -euo pipefail
umask 077
export KUBECONFIG=$PWD/testconfig
pids=()
trap 'kill "${pids[@]}" 2>/dev/null || true' EXIT
./etcd --data-dir data --listen-client-urls http://127.0.0.1:22379 --advertise-client-urls http://127.0.0.1:22379 --listen-peer-urls http://127.0.0.1:22380 --initial-advertise-peer-urls http://127.0.0.1:22380 --initial-cluster default=http://127.0.0.1:22380 >etcd.log 2>&1 &
pids+=($!)
./kube-apiserver --etcd-servers=http://127.0.0.1:22379 --bind-address=127.0.0.1 --advertise-address=127.0.0.1 --secure-port=26450 --service-cluster-ip-range=10.50.0.0/24 --client-ca-file=ca.crt --tls-cert-file=server.crt --tls-private-key-file=server.key --authorization-mode=RBAC --service-account-key-file=sa.key --service-account-signing-key-file=sa.key --service-account-issuer=https://localhost --audit-log-mode=blocking --audit-policy-file=audit-policy.yaml --audit-log-path="$PWD/feed" >api.log 2>&1 &
pids+=($!)
for i in {1..40};do if kubectl get --raw /readyz 2>/dev/null;then break;fi;sleep 1;done
kubectl get --raw /readyz
./kube-controller-manager --kubeconfig="$KUBECONFIG" --authentication-kubeconfig="$KUBECONFIG" --authorization-kubeconfig="$KUBECONFIG" --bind-address=127.0.0.1 --secure-port=26451 --leader-elect=false --controllers=deployment,replicaset,serviceaccount --root-ca-file=ca.crt --service-account-private-key-file=sa.key >controller.log 2>&1 &
pids+=($!)
echo ready
while [[ ! -f finished ]];do for pid in "${pids[@]}";do kill -0 "$pid";done; sleep 2;done

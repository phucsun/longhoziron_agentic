#!/bin/bash
# Run only inside a new private working directory with cached binaries.
set -euo pipefail
umask 077
test ! -e data
openssl req -newkey rsa:2048 -x509 -nodes -keyout ca.key -out ca.crt -subj /CN=local50 -days 2 2>/dev/null
for n in server agent writer observer; do
 cn=$n
 if [[ $n == observer ]]; then cn=observer/O=system:masters; fi
 openssl req -newkey rsa:2048 -nodes -keyout $n.key -out $n.csr -subj "/CN=$cn" 2>/dev/null
 echo "subjectAltName=IP:127.0.0.1" >ext
 openssl x509 -req -in $n.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out $n.crt -days 2 -extfile ext 2>/dev/null
done
openssl genrsa -out sa.key 2048 2>/dev/null
export KUBECONFIG=$PWD/testconfig
kubectl config set-cluster loop50 --server=https://127.0.0.1:26450 --certificate-authority="$PWD/ca.crt"
kubectl config set-credentials observer --client-key="$PWD/observer.key" --client-certificate="$PWD/observer.crt"
kubectl config set-context local50 --cluster=loop50 --user=observer
kubectl config use-context local50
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

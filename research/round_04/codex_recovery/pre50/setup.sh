set -euo pipefail
cd .pilot50
export KUBECONFIG=$PWD/testconfig
test "$(kubectl config current-context)" = local50
kubectl get --raw /readyz
for n in lab50 twin50;do
 kubectl create namespace "$n"
 kubectl create role experiment --verb=get,list,patch --resource=deployments.apps,services,statefulsets.apps,daemonsets.apps -n "$n"
 kubectl create rolebinding experiment --role=experiment --user=agent --user=writer -n "$n"
done
export KUBECONFIG=$PWD/agentconfig
kubectl config set-cluster loop50 --server=https://127.0.0.1:26450 --certificate-authority="$PWD/ca.crt"
kubectl config set-credentials agent --client-key="$PWD/agent.key" --client-certificate="$PWD/agent.crt"
kubectl config set-context agent50 --cluster=loop50 --user=agent
kubectl config use-context agent50
kubectl auth whoami

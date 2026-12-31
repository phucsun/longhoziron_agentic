set -euo pipefail
cd .pilot49
export KUBECONFIG=$PWD/testconfig
test "$(kubectl config current-context)" = local49
kubectl get --raw /readyz
for n in lab49 twin49;do
 kubectl create namespace "$n"
 kubectl create role experiment --verb=get,list,patch --resource=deployments.apps,services,statefulsets.apps,daemonsets.apps -n "$n"
 kubectl create rolebinding experiment --role=experiment --user=agent --user=writer -n "$n"
done
export KUBECONFIG=$PWD/agentconfig
kubectl config set-cluster loop49 --server=https://127.0.0.1:26449 --certificate-authority="$PWD/ca.crt"
kubectl config set-credentials agent --client-key="$PWD/agent.key" --client-certificate="$PWD/agent.crt"
kubectl config set-context agent49 --cluster=loop49 --user=agent
kubectl config use-context agent49
kubectl auth whoami

#!/bin/bash
# Namespaces and identities for the live panel on stratus51 only. Tokens stay outside the repo.
set -euo pipefail
R=/home/tasdus_117/projects/longhoziron_agentic; export KUBECONFIG=$R/.pilot51/kubeconfig; C=$PANEL53_CRED; umask 077; mkdir -p $C
[ "$(kubectl config current-context)" = kind-stratus51 ]
for n in lab53 twin53; do kubectl create ns $n --dry-run=client -o yaml | kubectl apply -f - >/dev/null; done
for a in agent53 literal53 responder53 controller53 unbound53 admin53; do kubectl -n lab53 create sa $a --dry-run=client -o yaml | kubectl apply -f - >/dev/null; done
for n in lab53 twin53; do
kubectl apply -f - >/dev/null <<Y
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: writer53, namespace: $n}
rules:
- {apiGroups: [apps], resources: [deployments], verbs: [get, list, patch]}
- {apiGroups: [""], resources: [configmaps, services], verbs: [get, list]}
- {apiGroups: [apps], resources: [statefulsets, daemonsets], verbs: [get, list]}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: admin53, namespace: $n}
rules:
- {apiGroups: [apps], resources: [deployments], verbs: [get, list, create, delete]}
Y
for a in agent53 literal53 responder53 controller53 unbound53; do kubectl -n $n create rolebinding $a --role=writer53 --serviceaccount=lab53:$a --dry-run=client -o yaml | kubectl apply -f - >/dev/null; done
kubectl -n $n create rolebinding admin53 --role=admin53 --serviceaccount=lab53:admin53 --dry-run=client -o yaml | kubectl apply -f - >/dev/null
done
python3 - <<P
import json,subprocess,base64
k=lambda *a:subprocess.check_output(['kubectl',*a],text=True)
c=json.loads(k('config','view','--minify','--raw','-o','json')); cl=c['clusters'][0]['cluster']
tok={a:k('-n','lab53','create','token',a,'--duration=6h').strip() for a in 'agent53 literal53 responder53 controller53 unbound53 admin53'.split()}
json.dump(dict(server=cl['server'],tokens=tok),open('$C/api.json','w')); open('$C/ca.crt','wb').write(base64.b64decode(cl['certificate-authority-data']))
c['users'][0]['user']={'token':tok['agent53']}; c['contexts'][0]['context']['namespace']='lab53'; json.dump(c,open('$C/agentconfig','w'))
P
echo panel identities ready

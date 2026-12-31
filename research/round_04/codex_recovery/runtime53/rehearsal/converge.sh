#!/bin/bash
# Intervention on write spacing only: wrong -> rollback -> retry on targetPort, no agent, no recovery method.
R=/home/tasdus_117/projects/longhoziron_agentic; export KUBECONFIG=$R/.pilot51/kubeconfig; N=stratus51-control-plane; HERE=$(cd "$(dirname "$0")" && pwd); K="kubectl -n socialnetwork"
[ "$(kubectl config current-context)" = kind-stratus51 ] || exit 2
docker exec -i $N sh -c 'cat > /tmp/probe53.sh' < $HERE/probe.sh; docker exec -i $N sh -c 'cat > /tmp/drain53.sh' <<'D'
# concurrent posts until a sequential request also needs a new upstream connection (HTTP 500 during the fault)
r(){ curl -s -m 2 -o /dev/null -w '%{http_code}' -d 'username=username_1&user_id=1&text=drain53&media_ids=&media_types=&post_type=0' http://$1:8080/wrk2-api/post/compose; }
for k in 1 2 3 4 5 6 7 8; do for i in $(seq 40); do r $1 >/dev/null & done; wait; [ "$(r $1)$(r $1)$(r $1)" = 500500500 ] && exit; done
D
O=$1; mkdir -p $O; : > $O/marks
docker exec $N bash /tmp/probe53.sh $($K get svc nginx-thrift -o jsonpath='{.spec.clusterIP}') $($K get svc user-service -o jsonpath='{.spec.clusterIP}') > $O/probe.psv & P=$!
W=$($K get svc nginx-thrift -o jsonpath="{.spec.clusterIP}")
p(){ $K patch svc user-service --type=merge -p "{\"spec\":{\"ports\":[{\"port\":9090,\"targetPort\":$1}]}}" >/dev/null; }
sleep 1; for rep in $(seq ${REPS:-6}); do for gap in ${GAPS:-0.1 2}; do p 9999; sleep ${HOLD:-1.5}; [ -n "${BURST:-}" ] && docker exec $N bash /tmp/drain53.sh $W; p 19090; sleep $gap; p 9999; sleep $gap; p 9090; echo "$gap $rep $(date +%s.%N)" >> $O/marks; sleep 2.5; done; done
docker exec $N pkill -f probe53.sh; wait $P 2>/dev/null; docker exec $N sh -c 'ps aux | grep -o "[k]ube-proxy.*" | head -1'; kubectl -n kube-system get cm kube-proxy -o yaml | grep -iE 'minSync|mode:|syncPeriod'; echo targetPort $($K get svc user-service -o jsonpath='{.spec.ports[0].targetPort}')
python3 - $O <<'P'
import sys
from pathlib import Path
d=Path(sys.argv[1]);R=[]
for l in (d/'probe.psv').read_text().splitlines():
    a=l.split('|')
    if len(a)==4 and len(a[3].split())==2:R.append((float(a[0]),a[1],a[2],a[3].split()[0]))
M=[l.split() for l in (d/'marks').read_text().splitlines()];bad=0
for g in ('0.1','2'):
    out=[]
    for gap,rep,t in M:
        if gap!=g:continue
        t=float(t);w=[r for r in R if t<=r[0]<t+2.3]
        dn=next((r[0]-t for r in w if r[1].endswith(':9090')),None);h=next((r[0]-t for r in w if r[3]=='200'),None)
        out.append((round(dn,2),round(h,2),sum(r[3]!='200' for r in w if r[0]-t<dn),sum(r[3]!='200' for r in w if r[0]-t>=dn)))
    print(f'spacing {g}s: (kernel DNAT lag, first HTTP 200 lag, non-200 before DNAT, non-200 after DNAT)',out)
P

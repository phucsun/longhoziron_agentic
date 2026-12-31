"""Read-only sampling for attribution. No data returned to the agent."""
import time,subprocess as sp,json,fcntl
from pathlib import Path
root=Path(__file__).resolve().parents[4]/'.venv-pc17/official21'
lock=open(root/'watch_ours22.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
while sp.run(['pgrep','-f','^python3 -u .*queue_ours22.py [235]$'],stdout=sp.DEVNULL).returncode==0:
    for i in (2,3,5):
        d=root/('ourstask'+str(i))
        key='ours'+str(i)
        cfg=root/(key+'.kube')
        if not (d/'events.jsonl').exists() or not cfg.exists():continue
        if sp.run(['pgrep','-f','^/.*python -I -B -u .*/pilot_ours22.py '+str(i)+'$'],stdout=sp.DEVNULL).returncode:continue
        cmd=['kubectl','--kubeconfig',cfg,'--context','kind-stratus21'+key,'--request-timeout=6s']
        rows=[]
        for resource in ['deployments','services']:
            try:
                items=json.loads(sp.check_output(cmd+['get',resource,'-A','-o','json'],timeout=12))['items']
                for x in items:
                    m=x['metadata']
                    if m['namespace'] in ('kube-system','observe','openebs','local-path-storage','kube-public','kube-node-lease','default'):continue
                    s=x['spec']
                    row=dict(ns=m['namespace'],kind=x['kind'],name=m['name'],uid=m['uid'],version=m['resourceVersion'])
                    if resource=='services':row['ports']=s.get('ports',[])
                    else:
                        row.update(replicas=s.get('replicas'),ready=x.get('status',{}).get('readyReplicas',0),
                            containers=[{k:c.get(k) for k in ('name','image','resources')} for c in s['template']['spec']['containers']])
                    rows.append(row)
            except (KeyError,ValueError,sp.SubprocessError) as e:print(time.time(),i,str(e),flush=True)
        with open(d/'samples22.jsonl','a') as f:print(json.dumps(dict(t=time.time(),rows=rows)),file=f)
    time.sleep(10)

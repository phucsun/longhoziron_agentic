"""Sequential Original series. Start while task 2 is active. No cluster reuse."""
import fcntl,os,sys,subprocess as sp,json,time,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
os.chdir(base)
lock=open('queue22.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def active():
    return sp.run(["pgrep","-f","^/.*python -I -B -u .*/series22.py "+str(i)+"$"],stdout=sp.DEVNULL).returncode==0
def call(*cmd):
    return sp.check_output(cmd,text=True).strip()
def checkpoint():
    sp.run([sys.executable,here/'save22.py',str(i)],check=True)
def clear():
    info=json.loads((here/(name+'.checkpoint.json')).read_text())
    assert info['complete'] and not active()
    for file,digest in info['sha256'].items():
        assert hashlib.sha256((base/name/file).read_bytes()).hexdigest()==digest
    cfg=base/(key+'.kube')
    kube=['kubectl','--kubeconfig',cfg]
    cluster='stratus21'+key
    assert call(*kube,'config','current-context')=='kind-'+cluster
    assert set(call('kind','get','nodes','--name',cluster).split())=={cluster+'-control-plane',cluster+'-worker'}
    assert set(call(*kube,'get','nodes','-o','name').split())=={'node/'+cluster+'-control-plane','node/'+cluster+'-worker'}
    for attempt in range(18):
        jobs=json.loads(call(*kube,'get','jobs','-A','-o','json'))['items']
        pods=json.loads(call(*kube,'get','pods','-A','-o','json'))['items']
        if all(not j['status'].get('active') and j['status'].get('succeeded',0)>=j['spec'].get('completions',1) for j in jobs) and all(p['metadata']['namespace'] in ('kube-system','local-path-storage') or p['status']['phase']=='Succeeded' for p in pods):
            break
        time.sleep(5)
    else:raise RuntimeError('hold resources pending review')
    print('verified',name,len(jobs),'completed jobs',flush=True)
    sp.run(['kind','delete','cluster','--name',cluster,'--kubeconfig',cfg],check=True)
for i in range(int(sys.argv[1]),14):
    assert 2<=i<=13
    key=chr(ord('g')+i-2)
    name='originaltask'+str(i)
    print(time.asctime(),name,flush=True)
    if i==2:
        assert (base/name/'events.jsonl').exists()
        while active():time.sleep(10)
    else:
        assert not (base/name).exists() and not (here/(name+'.checkpoint.json')).exists()
        status=sp.run(['bash',here/'next22.sh',str(i)]).returncode
        print('exit',status,flush=True)
    checkpoint()
    clear()

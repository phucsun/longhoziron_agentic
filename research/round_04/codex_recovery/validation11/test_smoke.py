"""Offline transport contract test only. No Kubernetes output used as evidence."""
import sys,runpy,tempfile,json,subprocess,io,contextlib
from pathlib import Path
from unittest.mock import patch
here=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=here,prefix='live.') as tmp:
    p=Path(tmp);(p/'name').write_text('lhai-fixture');(p/'isolated.yaml').touch()
    def fake(a,**kw):
        global obj,n
        assert a[:6]==['kubectl','--kubeconfig',str(p/'isolated.yaml'),'--context','kind-lhai-fixture','--request-timeout=15s']
        a=a[6:];s=''
        if a[0]=='-n':a=a[2:]
        if a[0]=='config':s='kind-lhai-fixture'
        elif a[:2]==['create','configmap']:obj=dict(apiVersion='v1',kind='ConfigMap',metadata=dict(name='demo',resourceVersion='3',uid='id'),data=dict(A='old',B='old'))
        elif a[:2]==['get','deployment,rs,pods']:
            s=json.dumps(dict(items=[dict(kind=k,metadata=dict(name='x',resourceVersion='1'),spec=dict(replicas=n),status=dict(readyReplicas=n)) for k in ['Deployment','ReplicaSet']+['Pod']*n]))
        elif a[0]=='get':s=json.dumps(obj)
        elif a[0]=='patch':
            if '--dry-run=server' in a:s='patched (server dry run)'
            elif '--type=json' in a:obj['data']['A']='old'
            else:obj['data'].update(json.loads(a[-1])['data'])
        elif a[0]=='apply':s='applied'
        elif a[0]=='scale':n=int(a[-1][-1])
        elif a[0]=='create':n=1
        else:raise AssertionError(a)
        return subprocess.CompletedProcess(a,0,s,'')
    sys.argv=['smoke.py',tmp]
    with patch('subprocess.run',fake),contextlib.redirect_stdout(io.StringIO()) as out:
        runpy.run_path(str(here/'smoke.py'),run_name='__main__')
    lines=list(map(json.loads,out.getvalue().splitlines()))
    assert len(lines)==6 and all(a['msg'].startswith('Rolled back') for a in lines[:2])
    print('Offline transport contract OK')

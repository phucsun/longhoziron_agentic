"""Pilot-only identity split. Benchmark lifecycle stays on its isolated cluster admin."""
import json, os, shlex, subprocess as sp, tempfile, time
from pathlib import Path
ns='test-social-network'
def setup():
    global temp
    temp=tempfile.TemporaryDirectory()
    def k(*args):
        return sp.check_output(['kubectl','-n',ns,*args],text=True,timeout=25)
    k('create','role','pilot-writer','--verb=get,list,patch','--resource=services,deployments.apps,statefulsets.apps,daemonsets.apps')
    k('create','role','agent-pods','--verb=get,list','--resource=pods')
    k('create','rolebinding','agent-pods','--role=agent-pods','--serviceaccount='+ns+':agent46')
    for name in ['agent46','external46']:
        k('create','sa',name)
        k('create','rolebinding',name,'--role=pilot-writer','--serviceaccount='+ns+':'+name)
        c=json.loads(k('config','view','--minify','--raw','-o','json'))
        c['users'][0]['user']={'token':k('create','token',name,'--duration=20m').strip()}
        c['contexts'][0]['context']['namespace']=ns
        f=Path(temp.name)/name
        f.write_text(json.dumps(c))
        if json.loads(k('--kubeconfig',str(f),'auth','whoami','-o','json'))['status']['userInfo']['username']!='system:serviceaccount:'+ns+':'+name:
            raise RuntimeError('pilot identity mismatch')
    # Probe the effective permissions with the same credentials as the tool.
    for role in ('agent46','external46'):
        for verb in ('get','list','patch'):
            ans=sp.run(['kubectl','--kubeconfig',str(Path(temp.name)/role),'-n',ns,'auth','can-i',verb,'pods'],capture_output=True,text=True,timeout=20)
            expected='yes' if role=='agent46' and verb!='patch' else 'no'
            if ans.stdout.strip()!=expected: raise RuntimeError('RBAC mismatch')
    k('--kubeconfig',str(Path(temp.name)/'agent46'),'get','pods','-o','name')
    print('POD_RBAC_VERIFIED',flush=True)
    os.environ['PILOT_AGENT_CONFIG']=str(Path(temp.name)/'agent46')

def env(role='agent46'):
    return dict(PATH=os.environ['PATH'], HOME=temp.name,KUBECONFIG=str(Path(temp.name)/role))

def check(command):
    args=shlex.split(command)
    if args[0]!='kubectl' or args[1] not in ('get','describe','patch'):
        raise ValueError('pilot allows get/describe/patch only')
    for token in args[2:]:
        if token.startswith('-') and token.split('=')[0] not in ('-o','--output','--type','-p','--patch','-n','--namespace','--dry-run','--selector','-l'):
            raise ValueError('unsupported pilot flag')
        if 'file' in token.lower() and 'path' in token.lower():
            raise ValueError('no client files')
    return args

def invoke(command, **kwargs):
    return sp.run(shlex.split(command),env=env(),timeout=30,**kwargs)

def intervene():
    scenario=os.environ['PILOT_SCENARIO']
    out=Path(os.environ['PILOT_OUTPUT'])/'external.jsonl'
    if scenario=='official' or out.exists(): return
    def execute(*args):
        return json.loads(sp.check_output(['kubectl','-n',ns,*args,'-o','json'],env=env('external46'),text=True,timeout=20))
    before=execute('get','svc','user-service')
    port=before['spec']['ports'][0]['targetPort']
    if port==9999: return
    def assignment(n): return {'ports':[{'port':9090,'targetPort':n}]}
    interventions={'independent':[{'selector':{'extra':'keep'}}],'same':[assignment(29090)],'aba':[assignment(29090),assignment(port)]}
    with out.open('x') as f:
        for spec in interventions[scenario]:
            result=execute('patch','svc','user-service','--type=merge','-p',json.dumps({'spec':spec}))
            f.write(json.dumps(dict(spec=spec,rv=result['metadata']['resourceVersion']))+'\n')
            f.flush()
    time.sleep(2)

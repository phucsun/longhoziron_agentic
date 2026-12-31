"""One transaction per fresh Deployment. Environment code and separate native twin."""
from pathlib import Path
import json,os,sys,time,requests,subprocess,uuid,random
from types import SimpleNamespace as NS
from copy import deepcopy
from unittest.mock import patch
from semantic import changes,Unknown,overlap
from adapter import rv,uid,spec,plan,history,compile_patch
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery,Keyed
from stratus.utils import _cleanup_kubernetes_yaml
from canonical22 import delta,code
from effects import assign
home=Path('.pilot50').resolve()
assert Path(os.environ['KUBECONFIG'])==home/'agentconfig'
assert subprocess.check_output(['kubectl','config','current-context'],text=True).strip()=='agent50'
os.environ.update(STRATUS_DEDICATED_WRITER='1',STRATUS_LITERAL_MERGE='0')
from integration import SemanticRecovery
from effects import reverse
from stratus.tools.mitigation.rollback_tool import RollbackTool
src=(Path(__file__).parents[1]/'parent13/component.py').read_text()
exec(src[src.index('class Checked'):src.index('def patch_local')])
os.environ.update(SCR_CONTROLLER='observer',SCR_BLOCKING_AUDIT='1',STRATUS_MERGE_PRINCIPAL='writer')
H=history()
sessions={}
for actor in ['observer','agent','writer']:
 s=sessions[actor]=requests.Session()
 s.verify=str(home/'ca.crt');s.trust_env=False
 s.cert=(str(home/(actor+'.crt')),str(home/(actor+'.key')))
def call(actor,verb,body=None,typ='json',ns='lab50',allow=()):
    path='https://127.0.0.1:26450/apis/apps/v1/namespaces/'+ns+'/deployments'
    if verb!='POST':path+='/'+name
    r=sessions[actor].request(verb,path,json=body,headers={'Content-Type':'application/'+typ},timeout=8)
    if r.status_code not in allow:r.raise_for_status()
    return r.json(),r.headers.get('Audit-Id')
def wait(ns='lab50'):
    end=time.monotonic()+10
    while time.monotonic()<end:
        obj=call('agent','GET',ns=ns)[0]
        if obj['status'].get('observedGeneration')==obj['metadata']['generation']:
            time.sleep(.12)
            fresh=call('agent','GET',ns=ns)[0]
            if rv(fresh)==rv(obj):return fresh
        time.sleep(.05)
    raise RuntimeError('controller failed to observe generation')
def deploy(ns):
    labels={'case':name}
    obj=dict(apiVersion='apps/v1',kind='Deployment',metadata=dict(name=name),spec=dict(replicas=1,minReadySeconds=7,selector={'matchLabels':labels},template=dict(metadata=dict(labels=labels),spec=dict(containers=[dict(name='social-graph-service',image='registry.k8s.io/pause:3.10')]))))
    call('observer','POST',obj,ns=ns)
    return wait(ns)
def command(key,n,op='replace'):
    return {'op':op,'path':'/spec/'+key,'value':n}
def write(ns,ops,typ='json-patch+json'):
    o,_=call('writer','PATCH',ops,typ,ns,allow=(422,))
    if o.get('code')==422:
        assert ops[0]['op']=='test' and ns=='twin50'
    return wait(ns)
def external(case,ns):
    if case in ('independent','race'):write(ns,[command('minReadySeconds',13)])
    if case in ('same','aba'):
        write(ns,[command('replicas',5)])
        if case=="aba":write(ns,[command("replicas",2)])
    if case=='dependent':write(ns,[command('replicas',2,'test'),command('minReadySeconds',13)])
    if case=='missing':write(ns,[command('minReadySeconds',9)])
def raw(start):
    with (home/'feed').open('rb') as f:
        f.seek(start)
        return [json.loads(line) for line in f if line.endswith(b'\n') and name.encode() in line and b'"deployments"' in line and b'"ResponseComplete"' in line and b'"lab50"' in line and (b'"verb":"patch"' in line or b'"verb":"update"' in line)]
def projection_rows(b,w,l):
    return list(delta(spec(b),spec(w),spec(l)))
def simple(method,b,w,l,events):
    dest=deepcopy(spec(l))
    touched=set()
    if method=='owner':
        hist=[(True,spec(b),spec(w))]
        prev=spec(w)
        for e in events:
            if e['responseStatus']['code']==200 and e['user']['username']=='writer':
                after=spec(e['responseObject']);hist.append((False,prev,after));prev=after
        dest=reverse(hist,spec(l),uid(b),'owner',None)
        return compile_patch('ours',uid(b),rv(l),spec(l),dest,H),dest,[]
    if method=='field':
        if any(e['user']['username']=='unbound' for e in events):raise Unknown('missing identity')
        for e in events:
            if e['user']['username']!='writer' or e['responseStatus']['code']!=200:continue
            req=e['requestObject']
            if not isinstance(req,list):raise Unknown('opaque writer')
            touched.update(tuple(op['path'].split('/')[2:]) for op in req if op['op']!='test')
    for path,old,new,current in projection_rows(b,w,l):
        if code(current)==code(new) and not any(overlap(path,t) for t in touched):assign(dest,path,old)
    return compile_patch('ours',uid(b),rv(l),spec(l),dest,H),dest,[]
def test(case,method,d):
    global name
    name='unit-'+uuid.uuid4().hex[:10]
    b=deploy('lab50')
    cfg=NS(namespace='lab50',audit_actor='agent',audit_log_path=str(home/'feed'),output_dir=str(d))
    node=NS()
    nodes=[node]
    rb=NS(action_stack=NS(stack=nodes,peek=lambda:nodes[0],pop=nodes.pop))
    ctl=SemanticRecovery(cfg)
    original_records=ctl.records
    def mask(events):
        if case=='missing':
            for e in events:
                if e['user']['username']=='writer':e['user']['username']='unbound'
        return events
    ctl.records=lambda *args:mask(original_records(*args))
    ctl.offsets={id(node):ctl.cursor()}
    ctl.journal=Keyed([dict(uid=uid(b),spec=b['spec'],kind='Deployment')])
    ctl._history=H
    ctl.attach_rollback(rb)
    start=(home/'feed').stat().st_size
    if case=='controller':
        req=json.loads((Path(__file__).parents[1]/'pre49/replay.jsonl').read_text().splitlines()[int(case=='restart')])['request']
        w,aid=call('agent','PATCH',req,'strategic-merge-patch+json')
    else:
        w,aid=call('agent','PATCH',[{"op":"test","path":"/metadata/resourceVersion","value":rv(b)},command("replicas",2)],'json-patch+json')
    receipt=wait()
    ctl.receipts[id(node)]=(('Deployment',name,'lab50'),b,receipt)
    if case!='race':external(case,'lab50')
    pre=wait()
    raced=False
    def race():
        nonlocal raced,pre
        if case=='race' and not raced:
            raced=True
            external(case,'lab50')
            pre=wait()
    def result():
        calls=[]; proofs=[]; rejected=[]; reason=None;verified=False
        stamp=time.perf_counter()
        if method in ('original','checked'):
            # Same kubectl apply and cleaned YAML as RollbackTool for Deployment.
            y=_cleanup_kubernetes_yaml(json.dumps(b))
            race()
            import yaml
            try:(Checked if method=='checked' else RollbackTool).model_construct()._apply_yaml_deployment(yaml.safe_load(y))
            except RuntimeError as ex:reason=str(ex)
            calls.extend(["apply","apply"])
        elif method=='semantic':
            run=subprocess.run
            def observe(args,*a,**kw):
                calls.append(args[1])
                if args[1]=='patch':race()
                return run(args,*a,**kw)
            with patch('subprocess.run',observe):msg=rb._run('rollback')
            if nodes:reason=msg
            else:verified=True
        else:
            for attempt in range(2):
                l=call('agent','GET')[0];calls.append('get')
                if uid(b)!=uid(l):reason='identity';break
                records=mask(raw(start))
                try:
                    ops,dest,proof=simple(method,b,w,l,records)
                except Unknown as err:reason=str(err);break
                proofs.append(dict(ops=ops,proof=proof))
                race()
                res,_=call('agent','PATCH',ops,'json-patch+json',allow=(409,422));calls.append('patch')
                if res.get('code') in (409,422):
                    rejected.append(res['code'])
                    if not attempt:continue
                    reason='conflict';break
                back=call('agent','GET')[0];calls.append('readback')
                verified=uid(back)==uid(b) and spec(back)==dest
                if not verified:reason='readback'
                break
        elapsed=1000*(time.perf_counter()-stamp)
        return dict(calls=calls,ms=elapsed,proofs=proofs,rejected=rejected,reason=reason,verified=verified)
    row=result()
    race()  # after refusal when there is no commit opportunity
    post=wait()
    events=raw(start)
    (d/'evidence.json').write_text(json.dumps(dict(base=b,write=w,receipt=receipt,pre=pre,post=post,events=events,aid=aid)))
    # Isolated ground truth after decision, no agent request in twin.
    twin=deploy('twin50')
    assert spec(twin)==spec(b)
    if case!='race' or raced:external(case,'twin50')
    twin=wait('twin50')
    (d/'twin.json').write_text(json.dumps(twin))
    wrong_before=changes(spec(pre),spec(twin))
    wrong_after=changes(spec(post),spec(twin))
    harm=any(not any(overlap(p,q) for q in wrong_before) for p in wrong_after)
    protected=changes(spec(b),spec(twin))
    preserved=not any(overlap(p,q) for p in protected for q in wrong_after) if protected else None
    row.update(changed=spec(pre)!=spec(post),case=case,method=method,name=name,receipt_drift=rv(receipt)!=rv(w),correct=not wrong_after,
        harm=harm,protected=preserved,needed=bool(wrong_before),abstained=bool(row['reason']),race=raced,
        wrong_before=list(wrong_before),wrong_after=list(wrong_after),same_uid=uid(post)==uid(b))
    return row
if __name__=='__main__':
 out=home/sys.argv[1];out.mkdir()
 cases=sys.argv[2:]
 for case in cases:
    methods=['original','checked','three','owner','field','semantic']
    random.Random('50'+case).shuffle(methods)
    for method in methods:
        d=out/(case+'-'+method);d.mkdir()
        row=test(case,method,d)
        with (out/'raw.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
        print(case,method,row['correct'],str(row['reason'])[:90],flush=True)

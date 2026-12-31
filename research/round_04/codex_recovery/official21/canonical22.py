"""Rollback adapter for the original stack. No access to task ids or scores."""
import json,sys,subprocess,shlex,yaml
from pathlib import Path
from copy import deepcopy
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'unified20'),str(here.parent/'live18')]
import policy,learner20
missing=object()
def require(ok):
    if not ok:raise policy.Refusal('unsupported or conflicting receipt')
def spec(x):
    return x['spec']
def comparable(x):
    # API serializer may emit a null, read-only PodTemplate timestamp or omit it.
    obj=deepcopy(spec(x))
    meta=obj.get('template',{}).get('metadata',{})
    if meta.get('creationTimestamp') is None:meta.pop('creationTimestamp',None)
    return obj
def uid(x):return x['metadata']['uid']
def pointer(path):
    return '/spec'+''.join('/'+str(k).replace('~','~0').replace('/','~1') for k in path)
def code(v):
    return None if v is missing else json.dumps(v,sort_keys=True,separators=(',',':'))
def delta(b,p,l,path=()):
    if code(b)==code(p):return
    if all(isinstance(v,dict) for v in (b,p,l)):
        for k in sorted(set(b)|set(p)):
            yield from delta(b.get(k,missing),p.get(k,missing),l.get(k,missing),path+(k,))
    elif all(isinstance(v,list) for v in (b,p,l)) and len(b)==len(p)==len(l) and all(isinstance(z,dict) and 'name' in z for z in b+p+l):
        names=lambda xs:[x['name'] for x in xs]
        if names(b)==names(p)==names(l) and len(set(names(b)))==len(b):
            for i,vs in enumerate(zip(b,p,l)):yield from delta(*vs,path+(i,))
        else:yield path,b,p,l
    else:yield path,b,p,l

def plan(b,p,l,history):
    # Atomic when membership changes. Unknown revisions of affected lists veto a patch.
    require(uid(b)==uid(p)==uid(l))
    rows=list(delta(spec(b),spec(p),spec(l)))
    receipts=[dict(uid=uid(x),data={pointer(r[0]):code(r[j]) for r in rows}) for j,x in enumerate((b,p,l),1)]
    trace={}
    # No independently instrumented consumer contracts in this adapter.
    patch,plans=learner20.choose(policy,*receipts,[],None,'full',history,trace)
    require(not plans)
    ops=[dict(op='test',path='/metadata/resourceVersion',value=l['metadata']['resourceVersion'])]
    expected=deepcopy(spec(l))
    for path,old,new,now in rows:
        key=pointer(path)
        if key not in patch:continue
        require(path)
        obj=expected
        for k in path[:-1]:obj=obj[k]
        if old is missing:
            ops.append(dict(op='remove',path=key))
            del obj[path[-1]]
        else:
            ops.append(dict(op='add' if now is missing else 'replace',path=key,value=old))
            obj[path[-1]]=deepcopy(old)
    return ops,expected

def install(nl,rollback,event):
    history=learner20.train()
    require(history)
    pending={}
    receipts={}
    generate=nl._gen_rollback_commands
    execute=nl._execute_kubectl_command
    def kub(args):
        r=subprocess.run(['kubectl',*args],capture_output=True,timeout=30)
        require(r.returncode==0)
        return json.loads(r.stdout)
    def get(ref):
        kind,name,ns=ref
        return kub(['get',kind,name,'-n',ns,'-o','json'])
    def prepare(self,command,dry_run_result):
        node=generate(self,command,dry_run_result)
        pending.clear()
        try:
            require(len(node.rollback)==1 and node.rollback[0].command_type=='file')
            state=yaml.safe_load(Path(node.rollback[0].content).read_text())
            kind=state['kind']
            m=state['metadata']
            require(kind in ('Deployment','Service','StatefulSet','DaemonSet') and m['namespace']==self.config.namespace)
            ref=kind,m['name'],m['namespace']
            b=get(ref)
            require(spec(b)==spec(state))
            argv=shlex.split(command)
            require(argv[0]=='kubectl' and argv[1] in ('patch','set','scale') and not any('dry-run' in x for x in argv))
            predicted=kub([*argv[1:],'--dry-run=server','-o','json'])
            require(uid(predicted)==uid(b))
            for field in ('annotations','labels'):
                require(b['metadata'].get(field)==predicted['metadata'].get(field))
            pending[command]=node,ref,b,predicted
        except Exception as exc:event('receipt_unavailable',reason=type(exc).__name__)
        return node
    def run(self,command):
        item=pending.pop(command,None)
        result=execute(self,command)
        if item:
            node,ref,b,predicted=item
            try:
                p=get(ref)
                require(uid(b)==uid(p) and comparable(p)==comparable(predicted))
                receipts[id(node)]=node,ref,b,p
                event('receipt',ref=ref,uid=uid(p),changed=spec(b)!=spec(p))
            except Exception as exc:event('unverified_write',reason=type(exc).__name__)
        return result
    def undo(self,argument):
        stack=self.action_stack
        event('rollback',depth=len(stack.stack))
        node=stack.peek()
        if node is None:return 'No more actions to rollback.'
        try:
            require(id(node) in receipts)
            saved,ref,b,p=receipts[id(node)]
            require(saved is node)
            l=get(ref)
            ops,target=plan(b,p,l,history)
            event('plan',ref=ref,paths=[x['path'] for x in ops[1:]],consumer_contracts=0)
            if len(ops)>1:
                kind,name,ns=ref
                kub(['patch',kind,name,'-n',ns,'--type=json','-p',json.dumps(ops),'-o','json'])
            after=get(ref)
            require(uid(after)==uid(l) and spec(after)==target)
            require(stack.peek() is node)
            stack.pop()
            del receipts[id(node)]
            event('verified',ref=ref,modified=len(ops)>1)
            return f'Rolled back the previous command: {node.action}, using rollback:{node.rollback[0].content}'
        except Exception as exc:
            event('retained',reason=type(exc).__name__)
            return 'Rollback failed.'
    nl._gen_rollback_commands=prepare
    nl._execute_kubectl_command=run
    rollback._run=undo

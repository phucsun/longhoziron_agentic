"""Actual rollback code path with intercepted apply. Explicit full payload semantics only."""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from adapter import propose,undo
from model import build,episode
src=here.parent/'parent13/component.py'
ns={'__file__':str(src)}
exec(compile(src.read_text().split('stack=ActionStack()')[0],str(src),'exec'),ns)
import tempfile,types,random
def obj(data,rv):
    return dict(apiVersion='v1',kind='ConfigMap',metadata=dict(name='demo',namespace='lab',uid='demo-uid',resourceVersion=rv),data=data)
with tempfile.TemporaryDirectory() as tmp:
 cfg=ns['StratusAgentConfig'](output_dir=tmp,namespace='lab',validate_rollback=False)
 for i in range(240):
    seed=15000+i//4
    lib,hist=build(seed)
    (D,pre,e,Q),l,Y,t=episode(lib,seed*10+i%4,'recur')
    g=random.Random(i)
    predata=dict(X=str(pre),D='0',**dict(zip('ABC',map(str,g.choices(range(3),k=3)))))
    now=dict(X=str(D[0][0][0][0]),D=str(i%2),**dict(zip('ABC',map(str,l))))
    goal=dict(now,X=str(pre),**dict(zip('ABC',map(str,t))))
    for method in ('original','fixed','root_wait','three_way','version','joint'):
        stack=ns['ActionStack']();stack.clear()
        cls=ns['Checked' if method=='fixed' else 'RollbackTool']
        tool=cls(stack,cfg)
        tool._store_resource_state=types.MethodType(ns['_store_resource_state'],tool)
        ns.update(live=obj(predata,'1'),fail=False,calls=[],sent=[])
        node=ns['_gen_rollback_commands'](tool,'kubectl patch configmap demo -n lab',ns['DryRunResult'](result=['patched (server dry run)']))
        stack.push(node)
        live=obj(now,'3');ns.update(live=live)
        reads=[];result=now.copy()
        if method in ('original','fixed'):
            msg=tool._run('undo')
            assert len(ns['sent'])==1
            result.update(ns['sent'][0]['data'])
        elif method=='joint':
            args=(live,hist,D,pre,e,Q,lambda q:reads.append(q) or Y[q],[0]*3)
            assert propose(*args) is None
            plan=propose(*args,attested=True)
            def write(o,p,rv,reject):
                out=ns['patch_local'](o,p,rv,reject)
                result.update(out['data'])
                return out
            assert not undo(stack,obj(now,'4'),plan,write,'XABC')
            assert not undo(stack,live,plan,write,'')
            assert undo(stack,live,plan,write,'XABC')==(plan is not None)
        elif method!='version':result['X']=str(pre)
        print(json.dumps([i,method,now,goal,result,len(reads)]))

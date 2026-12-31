"""Re-execute six scripted DEV incidents with a matched, disposable observation copy."""
import ast,random,hashlib
from dev import contexts,load28,available
from active import *
from transport import Cluster,json,uuid,time

def writer(client,ns):
    # The previously frozen application writer is run unchanged in a fresh namespace.
    source=root/'verify24/collect.py'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='c9f344e0d011f3131fd3177ebfdb08807fcdcd7d19ed345170c084c00ab44e99'
    tree=ast.parse(source.read_text())
    tree.body=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in ('Object','execute')]
    env=dict(session=client.session,url=client.api+'/namespaces/'+ns+'/configmaps',uuid=uuid)
    exec(compile(tree,str(source),'exec'),env)
    return env

def recover(es,rows,ref,k,can_read,read,observe):
    m=scalar(es,rows,ref,k)
    menu=[Query(x) for x in range(k+1) if x!=ref and x not in {z[0] for z in rows}]
    before=[q.x for q in menu if separating(m,q,k)]
    # Acquire a context reading only if no single test certifies all answers,
    # and every feasible reading results in agreement or a separating test.
    used=None
    if not before and can_read:
        blocks=[scalar(es,rows,ref,k,u) for u in range(k+1)]
        if all(not g or len({t for t,v in g})==1 or any(separating(g,q,k) for q in menu) for g in blocks):
            used=read()
            m=scalar(es,rows,ref,k,used)
    decision,log=decide(m,menu,observe,'B',k,random.Random(0),ref=ref)
    log.update(before=before,meter=used)
    return decision,log

def run(d):
    out=Path('matched')
    out.mkdir()
    c=Cluster(d)
    for i,es,a,old,r,k,get in contexts():
        if i not in (26,27,31,32,56,97):continue
        env=writer(c,c.namespace())
        # Only environment construction accesses the old fixture parameters.
        case=load28(i,'twin')
        assert case['group']=='drift'
        params=(0,case['demand'])
        schedule=case['schedule']
        source,rows,live=env['execute'](*params,schedule)
        assert [(x,y) for x,y,_ in rows]==[(x,y) for x,y,_ in old]
        signal=env['Object'](dict(demand=params[1]))
        probes=[]
        def measure(x):
            clone,records,_=env['execute'](*params,[x])
            probes.append(clone.log)
            return records[-1][1]
        start=time.perf_counter_ns()
        y,meta=recover(es,[(x,z,0) for x,z,_ in rows],source.initial['x'],k,available(i),
                       lambda:signal.call()['demand'],measure)
        if y is not None:source.call('PATCH',dict(x=source.initial['x'],y=y))
        final=source.call()
        elapsed=time.perf_counter_ns()-start
        twin,_,goal=env['execute'](*params,schedule,True)
        record=dict(i=i,meta=meta,y=y,live=live,final=final,goal=goal,real=source.log,
                    meter=signal.log,clones=probes,twin=twin.log,elapsed_ns=elapsed)
        with (out/f'{i}.json').open('x') as f:json.dump(record,f)
        print(i,meta,final==goal,flush=True)
if __name__=='__main__':run(sys.argv[1])

"""DEV joint reachability when one startup process binds both A and independent B."""
import json
from pathlib import Path
import sys
import tempfile
import shutil

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from vector20 import bindings, transform, learner20, batch

branches=['control','root','restricted','conservative','direct','full']
phases=['prior','during','late']

def decide(policy,reader,refs,b,p,l,probe,arm,history,trace):
    patch,writes=policy.root(b,p,l)
    restored=l['data']|patch
    spill={n for n,k in refs.items() if k not in writes and b['data'][k]!=l['data'][k]}
    if not spill:
        raise policy.Refusal('this experiment requires a changed collateral binding')
    # Undo the bad write without changing the external schedule. No labels from scoring.
    observed=probe(list(refs))
    if any(observed[n] not in {o['data'][k] for o in (b,p,l)} for n,k in refs.items()):
        raise policy.Refusal('unknown revision')
    required={n:b['data'][k] if k in writes else observed[n] for n,k in refs.items()}
    recreated={n:restored[k] for n,k in refs.items()}
    trace.update(observed=observed,required=required,recreated=recreated)
    if arm=='conservative':
        raise policy.Refusal('unresolved collateral effect')
    if arm=='root':
        return patch,{}
    if arm=='full':
        # The competing binding makes an unobserved restart inadmissible.
        # Compute the history preference for diagnosis only. Never let it bypass feasibility.
        model=learner20.Evidence(history)
        trace['risk']={n:model.estimate(('env',reader.continuous,l['data'][k]==p['data'][k]),'full')
                       for n,k in refs.items() if k in writes}
        possible={'keep':observed}
        if 'recreate' in reader.allowed:
            possible['recreate']=recreated
        trace['feasible']=[op for op,values in possible.items() if values==required]
        if not trace['feasible']:
            raise policy.Refusal('unreachable within allowed actions')
        restart='keep' not in trace['feasible']
    else:
        restart=any(observed[n]!=required[n] for n,k in refs.items() if k in writes)
        if restart and arm=='direct' and any(observed[n]!=recreated[n] for n in spill):
            raise policy.Refusal('restart would advance unrelated binding')
    if restart and 'recreate' not in reader.allowed:
        raise policy.Refusal('no recreate right')
    return patch,({reader.name:'recreate'} if restart else {})

def prepare(folder):
    transform(folder,'direct')
    path=folder/'experiment.py'
    text=path.read_text()
    for old,new in [
        ("fault={k:str(g.getrandbits(32)) for k in [a,c]}","fault={a:str(g.getrandbits(32))}"),
        ("(pre if case=='before' else post).append((name(),[a,c],'env'))",
         "post.append((name(),[a,b],'env'))"),
        ("case=='between'","case=='prior'"),
        ("        s.post=s.source()","        s.post=s.source()\n        if case=='during':create(s,post)"),
        ("case!='between'","case=='late'")]:
        assert text.count(old)==1,old
        text=text.replace(old,new)
    path.write_text(text)
    path=folder/'runtime.py'
    text=path.read_text()
    old="obligations[r.name]={n:end['data'][k] for n,k in bindings(final[r.name]).items()}"
    assert text.count(old)==1
    path.write_text(text.replace(old,"obligations[r.name]=self.targets[r.name]"))

def episode(folder,case,arm,i,dest):
    with tempfile.TemporaryDirectory(dir=here.parent) as tmp:
        work=Path(tmp)
        for name in ['runtime.py','policy.py','experiment.py']:
            shutil.copy(Path(folder)/name,work/name)
        prepare(work)
        sys.path.insert(0,tmp)
        import experiment,runtime,policy
        runtime.bindings=bindings
        history=learner20.train() if arm=='full' else []
        trace={}
        def values(s,p,names=None):
            names=names or list(bindings(p))
            raw=s.call('exec',p['metadata']['name'],'--','printenv',*names).splitlines()
            return dict(zip(names,raw,strict=True))
        runtime.Session.value=values
        original=runtime.Session.repair
        def repair(s,*args):
            if arm=='control':
                # A no-fault sibling needs no intervention and makes no certification.
                # Independent post readback below is used as target, never in another session.
                s.targets={n:values(s,p) for n,p in s.inventory()[1].items()}
            def choose(b,p,l,rs,pods,*unused):
                r,=rs
                pod=pods[r.name]
                def probe(names):
                    result=values(s,pod,names)
                    s.log['queries'].append([names,result,runtime.clock()])
                    return result
                result=decide(policy,r,bindings(pod),b,p,l,probe,arm,history,trace)
                s.targets={r.name:trace['required']}
                return result
            runtime.decide=choose
            original(s,*args)
        runtime.Session.repair=repair
        with tempfile.TemporaryDirectory(dir=here) as output:
            try:
                experiment.run(case,'control' if arm=='control' else 'direct',int(i),output)
            finally:
                for f in Path(output).glob('*.json'):
                    row=json.loads(f.read_text())
                    row.update(arm=arm,evidence=trace)
                    with (Path(dest)/f'{case}-{arm}-{i}.json').open('x') as out:
                        json.dump(row,out)

if __name__=='__main__':
    if len(sys.argv)>2:
        episode(*sys.argv[1:])
    elif sys.argv[1:]==['footprint']:
        batch('footprint',[[(c,a,i) for a in branches] for i,c in enumerate(phases,431)],__file__)

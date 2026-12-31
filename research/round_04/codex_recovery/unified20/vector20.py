"""Live two-key adapter. Execution still uses #18 guards, verification and watch."""
import json
import random
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from run import arms, batch, build
import learner20

variants = arms + ['stop', 'fence', 'fencefull']


def bindings(pod):
    c, = pod['spec']['containers']
    if c.get('envFrom') or c.get('volumeMounts'):
        raise ValueError("incomplete footprint")
    refs = {e['name']: e['valueFrom']['configMapKeyRef'] for e in c['env']}
    if len(refs) != 2 or len(c['env']) != 2 or any(
            x['name'] != 'demo' or x.get('optional') for x in refs.values()):
        raise ValueError("unknown or optional reference")
    return {n: x['key'] for n,x in refs.items()}


def authorize(b, p, l, refs, policy):
    _, changed = policy.root(b, p, l)
    if any(k not in changed and b['data'][k] != l['data'][k] for k in refs.values()):
        raise policy.Refusal('restart could advance independent key')


def transform(folder, arm):
    def edit(name, changes):
        path = folder / name
        text = path.read_text()
        for old, new in changes:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        path.write_text(text)
    # Change only fixture inputs. The phase label is never sent to decide().
    edit('experiment.py', [
        ("c['env']=[dict(name='ACTIVE',valueFrom=dict(configMapKeyRef=dict(name='demo',key=key)))]",
         "c['env']=[dict(name='OPT'+str(i),valueFrom=dict(configMapKeyRef=dict(name='demo',key=k))) for i,k in enumerate(key)]"),
        ("['p','q','r']", "['east','west','north']"),
        ("fault={a:str(g.getrandbits(32))}", "fault={k:str(g.getrandbits(32)) for k in [a,c]}"),
        ("pre,post=[],[]", "pre,post=[],[]\n    (pre if case=='before' else post).append((name(),[a,c],'env'))"),
        ("case=='early'", "case=='between'"),
        ("case!='early'", "case!='between'"),
        ("        s.before=s.source()", ("        s.phase='fence'\n        s.previous={n:pod_id(p) for n,p in s.inventory()[1].items()}\n        s.phase='setup'\n"
                                       if arm in ('fence','fencefull') else '')+"        s.before=s.source()"),
    ])
    edit('runtime.py', [
        ("records,read,drd,", "records,pods,drd,"),
        ("obligations[r.name]=(self.before if inherited else end)['data'][r.key]",
         """if bindings(final[r.name]) != bindings(pods[r.name]): raise Refusal('rewired')
                obligations[r.name]={n:end['data'][k] for n,k in bindings(final[r.name]).items()}"""),
    ])


def episode(folder, case, arm, i, dest):
    # Each worker has a private generated source tree, at the runtime's original depth.
    import shutil
    with tempfile.TemporaryDirectory(dir=here.parent) as tmp:
        work = Path(tmp)
        for name in ['experiment.py','policy.py','runtime.py']:
            shutil.copy(Path(folder)/name, work/name)
        transform(work, arm)
        sys.path.insert(0, tmp)
        import experiment, runtime, policy
        runtime.bindings = bindings
        hist = learner20.train() if arm in ('point','lookup','uncertain','full','fencefull') else []
        trace = dict(training=len(hist))

        def values(s,p,ns=None):
            names = list(bindings(p)) if ns is None else ns
            raw = s.call('exec',p['metadata']['name'],'--','printenv',*names).splitlines()
            return dict(zip(names,raw,strict=True))
        runtime.Session.value = values
        original = runtime.Session.repair

        def repair(s,*args):
            def decide(b,p,l,rs,pods,*unused):
                r, = rs
                pod = pods[r.name]
                refs = bindings(pod)
                authorize(b,p,l,refs,policy)
                def probe(names):
                    answer = values(s,pod,names)
                    s.log['queries'].append([names,answer,runtime.clock()])
                    return answer
                mode = {'fence':'shared','fencefull':'full'}.get(arm,arm)
                expanded = [policy.Reader(n,k,'env',r.continuous,r.allowed) for n,k in refs.items()]
                if mode == 'stop':
                    patch,changed = policy.root(b,p,l)
                    if 'recreate' not in r.allowed:
                        raise policy.Refusal('cannot restart')
                    for n,k in refs.items():
                        if k in changed and not r.continuous:
                            val = probe([n])[n]
                            if val == p['data'][k]:
                                return patch,{r.name:'recreate'}
                            if val != b['data'][k]:
                                raise policy.Refusal('unknown revision')
                    return patch,{}
                return learner20.choose(policy,b,p,l,expanded,probe,mode,hist,trace,
                                        groups={n:r.name for n in refs})
            runtime.decide = decide
            original(s,*args)
        runtime.Session.repair = repair
        with tempfile.TemporaryDirectory(dir=here) as output:
            try:
                experiment.run(case,'control' if arm=='control' else 'direct',int(i),output)
            finally:
                for f in Path(output).glob('*.json'):
                    row = json.loads(f.read_text())
                    row.update(arm=arm,evidence=trace)
                    with (Path(dest)/f'{case}-{arm}-{i}.json').open('x') as out:
                        json.dump(row,out)


if __name__ == '__main__':
    if len(sys.argv)>2:
        episode(*sys.argv[1:])
    elif sys.argv[1:] == ['vector']:
        jobs = [(c,a,i) for i,c in enumerate(['before','between','after'],421) for a in variants]
        random.Random(201).shuffle(jobs)
        batch('vector',[jobs],__file__)

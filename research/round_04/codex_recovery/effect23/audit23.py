"""Independent replay checks on the saved data, without Kubernetes or inference."""
from pathlib import Path
from collections import defaultdict
import csv,sys,re,json,subprocess,statistics,io,hashlib
root=Path(__file__).resolve().parent
work=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[3]/'.venv-pc17/official21/effect23'
def load(d,name):return json.loads((d/(name+'.json')).read_text())
def run(folder):
    extra=folder=='structure'
    arms=['original','checked','three','direct','owner','ours']
    if extra:arms+=[s+'K' for s in arms[2:]]
    cases=['S3','O4'] if extra else ['S1','S2','O1','O2','O3']
    base=work/folder
    expected={f'{c}-{r}-{a}' for c in cases for r in (1,2) for a in arms}
    assert {f.name for f in base.iterdir()}==expected
    raw=subprocess.check_output([sys.executable,'-B',root/('structure_score.py' if extra else 'score.py'),base],text=True)
    rows=list(csv.DictReader(io.StringIO(raw)))
    assert len(rows)==len(expected)
    common=defaultdict(set)
    namespaces=set()
    for d in sorted(base.iterdir()):
        case,rep,arm=d.name.split('-')
        records=list(map(json.loads,(d/'decisions.jsonl').read_text().splitlines()))
        ops=[x['cmd'] for x in records if x['kind']=='executed']
        ns=ops[0].split()[-1]
        assert re.fullmatch(r'r[0-9a-f]{14}',ns) and ns not in namespaces
        namespaces.add(ns)
        assert all(x.endswith(' -n '+ns) for x in ops)
        out=load(d,'outside')
        common[case].add((tuple(x.removesuffix(' -n '+ns) for x in ops),tuple(sorted((x['ref'],json.dumps(x['spec'],sort_keys=True)) for x in out))))
        if case in ('S1','S2','O2','S3','O4'):
            assert max(x['start'] for x in out[:2])<min(x['end'] for x in out[:2])
        old=load(d,'before')
        live=load(d,'live')
        final=load(d,'final')
        entries=load(d,'sensor')
        assert len({x['id'] for x in entries})==len(entries)
        assert len([x for x in entries if not x['self']])==len(out)
        assert len([x for x in entries if x['self']])==len(ops)-sum('kubectl get ' in s for s in ops)
        assert all(x['self'] for x in load(d,'commits'))
        assert all(old[k]['uid']==live[k]['uid']==final[k]['uid'] for k in ('Deployment','Service'))
        if case in ('O1','O2'):
            uid=old['Deployment']['uid']
            observed=[x['spec']['replicas'] for x in entries if x['uid']==uid]
            assert observed==([2] if case=='O1' else [2,3,2])
            other=base/('%s-%s-%s'%('O2' if case=='O1' else 'O1',rep,arm))
            for state in ('before','step0','live'):
                assert load(d,state)['Deployment']['spec']==load(other,state)['Deployment']['spec']
        if case.startswith('O'):assert load(d,'result')['trigger']==1
        for file,h in load(d,'checkpoint').items():
            data=(d/file).read_bytes()
            assert hashlib.sha256(data).hexdigest()==h
            assert not re.search(rb'eyJ[A-Za-z0-9_-]{24}|BEGIN [A-Z ]*PRIVATE KEY|Bearer [A-Za-z0-9_-]{12,}',data)
    assert all(len(s)==1 for s in common.values())
    print(folder,len(rows),'traces paired, isolated; SHA, trigger, commit counts, external overlap OK')
    for group,prefix in [('scripted','S'),('oracle','O')]:
        subset=[r for r in rows if r['case'][0]==prefix]
        result=io.StringIO()
        w=csv.DictWriter(result,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(subset)
        yield folder+'_'+group+'.csv',result.getvalue()
        totals=io.StringIO()
        summary=csv.writer(totals,lineterminator='\n')
        summary.writerow('arm n exact http pre_http activated recognized effects memory marker marker_n port preserved outside lost harm end_harm pods_retained converged commits median_s'.split())
        for arm in arms:
            rs=[r for r in subset if r['arm']==arm]
            def count(k):return sum(int(r[k] or 0) for r in rs)
            summary.writerow([arm,len(rs),*[count(k) for k in 'exact http pre_http activated recognized effects memory marker'.split()],sum(r['marker']!='' for r in rs),count('port'),count('preserved'),count('outside'),count('outside')-count('preserved'),*[count(k) for k in 'harm end_harm pods_retained converged commits'.split()],round(statistics.median(float(r['seconds']) for r in rs),3)])
        yield folder+'_'+group+'_summary.csv',totals.getvalue()
if __name__=='__main__':
    for folder in sys.argv[2:] or ('runs','structure'):
        for file,text in run(folder):
            dest=root/file
            if dest.exists():assert dest.read_text()==text
            else:dest.write_text(text)

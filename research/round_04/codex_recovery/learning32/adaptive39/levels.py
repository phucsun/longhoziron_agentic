"""Post-lock equivalence check. No change to primary endpoint or policy."""
from evaluate import *
def gain_for(index):
    values=[]
    for file in Path('dev').glob('*.json'):
        log=json.loads(file.read_text())['log']
        key=[r[3]['metadata']['name'] for r in log if r[0]=='create'][index-1]
        values.extend(value(r[5]) for r in log if r[0]=='before' and r[2][1:]==key)
    counts=Counter(values)
    mass=sum(index in q for q in queries)/len(queries)
    entropy=-sum((n/len(values))*math.log2(n/len(values)) for n in counts.values())
    return dict(IG=mass*entropy,cover=mass*sum(x!=y for x,y in product(counts,repeat=2))/2)
gains={j:gain_for(j) for j in (1,2)}
assert gains[1]==gains[2]
def score(folder):
    stats=Counter()
    for file in sorted(Path(folder).glob('*.json')):
        log=json.loads(file.read_text())['log']
        old={r[3]['metadata']['name']:value(r[3]) for r in log if r[0]=='setup'}
        # L1 sees actions with target identities but no old values, before execution.
        sequence=[r[2][1:] for r in log if r[0]=='patch']
        visible={}
        picks=defaultdict(list)
        if sequence and folder!='read':picks['L1']=[sequence[0]]
        seen=[]
        for role,_,tail,body,code,obj,_ in log:
            if role=='probe':
                seen.append(tail[1:])
                if code==200:visible[tail[1:]]=value(obj)
            if role=='create' and folder!='read':seen.append(body['metadata']['name'])
            if role!='before':continue
            key=tail[1:]
            if key in visible:continue
            # L2 skeleton: two slots, symmetric costs, unknown remaining branch.
            if not picks['L2']:picks['L2'].append(key)
            # L3 present overwrite with no preimage and no promised receipt.
            for label in ('L3','dependency','IG','cover','firstPatch'):
                gain={'L3':1,'dependency':1,**gains[len(seen)],'firstPatch':1}[label]
                if not picks[label] and gain>0:picks[label].append(key)
        assert len(seen)==2
        for label in ('L1','L2','L3','dependency','IG','cover','firstPatch'):
            assert picks[label]==picks['L3']
            retained=visible.copy()
            for r in log:
                if r[0]=='before' and r[2][1:] in picks[label]:retained[r[2][1:]]=value(r[5])
            for q in queries:
                need={seen[i-1] for i in q}&set(sequence)
                stats[label]+=int(all(retained.get(k)==old[k] for k in need))
        stats['count']+=len(picks['L3'])
    print(folder,dict(stats))
from collections import defaultdict
for folder in ['dev','write','read']:score(folder)

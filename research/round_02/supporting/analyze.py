import json,sys,collections,random
R=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
g=collections.defaultdict(list)
for r in R: g[r['model'],r['arm']].append(r)
def ci(x,B=2000):
    r=random.Random(0); m=sorted(sum(r.choices(x,k=len(x)))/len(x) for _ in range(B)); return f'{sum(x)/len(x):.2f} [{m[50]:.2f},{m[-50]:.2f}]'
print('model|arm|n|acc all|acc where moderator flipped|wrong(not UNKNOWN) on flipped|UNKNOWN flipped|scope names exactly moderator|scope includes unsupported attr|claims evidence sufficient')
for (m,a),v in sorted(g.items()):
    print(m,a,len(v),*[ci(x) for x in (
      [sum(p==q for p,q in zip(r['ans'],r['gold']))/len(r['gold']) for r in v],
      [sum(r['ans'][i]==r['gold'][i] for i in(0,1))/2 for r in v],
      [sum(r['ans'][i]==r['A'] for i in(0,1))/2 for r in v],
      [sum(r['ans'][i]=='UNKNOWN' for i in(0,1))/2 for r in v],
      [float(set(r['skill']['scope_attributes'])=={r['mod']}) for r in v],
      [float(bool(set(r['skill']['scope_attributes'])-{r['mod'],'none'})) for r in v],
      [float(r['skill']['evidence_sufficient_for_scope']) for r in v])],sep=' | ')

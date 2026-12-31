import json,exec15 as M,exec13 as E,exec13b as B,exec14 as F,exec11 as Y,exec8 as X
R=[json.loads(l) for l in open('ep15r.jsonl')];Z={z['seed']:z for z in map(json.loads,open('ep15.jsonl'))}
W=[r for r in R if r['n']==1 and not r['bac'] and r.get('nc') and not r['ok']]
F.SRC=F.SRC.replace("\nmain2()\n","""
for j in json.load(sys.stdin):
    G,ns=build(j['code']);box,Z,ref=learn2(G,ns,j['hist']+[[j['s0'],j['E']]],3000);Z=Z or {};Q=query2(G,ns,j['s0'],j['E'],set(j['skip']),box,Z,400,60)[0];T=j['rt']
    d=[(t,i,f,'thật',T[t].get(i,{}).get(f),'ra',Q[t].get(i,{}).get(f)) for t in T for i in set(T[t])|set(Q[t]) for f in set(T[t].get(i,{}))|set(Q[t].get(i,{})) if T[t].get(i,{}).get(f)!=Q[t].get(i,{}).get(f)]
    print(json.dumps([d,sorted(Z.get('X',{}))],ensure_ascii=False))
""")
for r in W:
    P,n=M.rules(r['seed']);h=E.nw(P,r['seed']);v=E.nw(P,8000+r['v']);c=Y.code(Z[r['seed']]);ci=Y.inst(c)
    o=F.box([dict(code=ci,ops=B.ops(ci),hist=[[h['s0'],h['E']]],s0=v['s0'],E=v['E'],rt=v['rt'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'])])[0]
    print('\n##',r['seed'],n,'v',r['v'],'ngoài miền',r['ngoaimien'],'| ngoại lệ đã mở:',o[1],'\nlệch',o[0][:4])
    # chỗ lệch đầu tiên giữa P và luật thật trong phản thực
    g={};exec(c,g);s=X.copy.deepcopy(v['s0'])
    for e in v['E']:
        if e['writer']=='agent':continue
        T=P[e['writer']](s,e)
        if e['writer']!='user':
            a=sorted(json.dumps(list(q)) for q in g[e['writer']](X.copy.deepcopy(s),e));b=sorted(json.dumps(list(q)) for q in T)
            if a!=b:
                ks=[e['input']['item']] if e['input'] else sorted({json.loads(q)[1].split('-')[-1] for q in set(a)^set(b)})
                print('lệch đầu tiên',e['id'],e['writer'],e['input'],'\n  P  :',[q for q in a if q not in b][:3],'\n  thật:',[q for q in b if q not in a][:3],'\n  hàng',[{k:s['item'][k]} for k in ks][:2],[s['cat'][s['item'][k]['cat']] for k in ks][:2]);break
        X.put(s,T)

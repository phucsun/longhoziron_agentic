"""Với mỗi ca ĐÚNG bị cờ: tìm bộ hằng số cụ thể vẫn khớp 100% lịch sử nguồn nhưng cho trạng thái phản thực khác. python3 chung13.py P T"""
import sys,json,exec13 as E,exec8 as X,exec9 as X9,exec11 as Y
SRC=E.SRC.split('def main():')[0]+'''
import random
for j in json.load(sys.stdin):
    G,ns=build(j['code']);box,b=learn(G,ns,j['s0h'],j['H'],{});r=random.Random(1);S0=j['pt'];res=None;fin=[abs(x) for v in box.values() for x in v if abs(x)<INF]or[50];M=max(fin)+20
    sites=j['fl'] or list(box);tries=0
    for tries in range(200):
        B={}
        for k in set(box)|set(sites):
            lo,hi=box.get(k,(-INF,INF));a=max(lo,-M);c=min(hi,M);u=.5 if not a<=.5<=c else .5
            t=r.uniform(a,c) if k in sites and r.random()<.5 else (0 if a<0<c else (a+c)/2);t=min(max(t,a+1e-6 if lo>-INF else a),c);B[k]=(t-1e-9,t)
        bb=1
        try:
            s=copy.deepcopy(j['s0h']);bb=0
            for e in j['H']:
                if e['writer'] not in('user','agent'):
                    o=outs(G,ns,e,s,B,1)[0]
                    if o[0]!=json.dumps(sorted(map(json.dumps,e['writes']))):bb=1;break
                put(s,e['writes'])
            if bb:continue
            q=query(G,ns,j['s0'],j['E'],set(j['skip']),B,1,1)[0]
            if json.dumps(q,sort_keys=True)!=S0:res=tries+1;break
        except Over:continue
    print(json.dumps(res))
'''
p,T=map(int,sys.argv[1:]);D=[json.loads(l) for l in open('ep13_dev.jsonl')];D=[z for z in D if z['ok'] and z['gap']]
P=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')];J=[]
for z in D[p::T]:
    q=P[z['prog']];w=X.world(q['seed']) if q['n']==60 else X9.world(q['seed'],q['n']);v=X.world(5000+z['v']);c=Y.inst(Y.code(q));sk=[e['id'] for e in v['E'] if e['writer']=='agent'];o=Y.runs([dict(code=c,s0=w['s0'],E=w['E'],skip=[],check=1,log=1),dict(code=c,s0=v['s0'],E=v['E'],skip=sk,check=0,log=1)])
    J.append(dict(code=c,s0h=w['s0'],H=w['E'],s0=v['s0'],E=v['E'],skip=sk,pt=json.dumps(E.J(v['rt']),sort_keys=True),fl=sorted({f[0] for f in Y.flags(o[0]['log'],o[1]['log'])})))
r=E.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',SRC],input=json.dumps(J),capture_output=True,text=True);print(r.stdout+r.stderr[-300:],end='')

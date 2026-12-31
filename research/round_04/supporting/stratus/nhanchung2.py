"""Ca chạy theo tập từ chối vì mơ hồ: có HAI bộ ngưỡng cụ thể cùng khớp cả hai nhật ký mà cho kết quả khác nhau không? python3 nhanchung2.py P T dev|conf"""
import sys,json,exec13b as B,exec13 as E,exec11 as Y,exec8 as X
src=open('setexec2.py').read().split("def main():")[0]+'''
import random
for j in json.load(sys.stdin):
    G,ns=build(j['code']);box={}
    for a,H in j['hist']+[[j['s0'],j['E']]]:box,_=learn(G,ns,a,H,box)
    r=random.Random(0);S=set();f=0
    for n in range(300):
        P=point(box,j['ops'],'gan' if n==0 else 'giua')
        if n>1:
            for k in P:
                lo,hi=box.get(k,(-INF,INF));lo=max(lo,-3000);hi=min(hi,3000)
                if r.random()<.5:t=r.choice([lo+.5,hi,r.uniform(lo,hi)]);t=hi if t<=lo or t>hi else t;P[k]=(t-1e-7,t)
        try:
            if any(learn(G,ns,a,H,P)[1] for a,H in j['hist']+[[j['s0'],j['E']]]):continue
            f+=1;S.add(json.dumps(query(G,ns,j['s0'],j['E'],set(j['skip']),P)[0],sort_keys=True))
        except Over:continue
        if len(S)>1:break
    print(json.dumps([j['seed'],len(S),f]))
'''
p,T,w=sys.argv[1:];K=[(z['prog'],z['v']) for z in map(json.loads,open(f'ep13b_{w}.jsonl')) if z['n']>1 and not z['bad'] and not z['badq']][int(p)::int(T)];J=[]
if w=='dev':Z=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(B.X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')]
else:Z=[z for z in map(json.loads,open(B.X10.F)) if z['arm']=='PROG' and z['khop']]
for i,v in K:
    z=Z[i];P=X.TRUE if w=='dev' else B.X10.rules(z['seed'])[0];h=(X.world(z['seed']) if z['n']==60 else B.X9.world(z['seed'],z['n'])) if w=='dev' else B.X10.clean(B.X10.world(z['seed']));q=E.nw(P,(5000 if w=='dev' else 7000)+v);c=Y.inst(Y.code(z))
    J.append(dict(seed=z['seed'],code=c,ops=B.ops(c),hist=[[h['s0'],h['E']]],s0=q['s0'],E=q['E'],skip=[e['id'] for e in q['E'] if e['writer']=='agent']))
r=E.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',src],input=json.dumps(J),capture_output=True,text=True);print(r.stdout+r.stderr[-300:],end='')

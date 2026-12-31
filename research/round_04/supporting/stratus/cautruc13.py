import json,collections,sys,exec8 as X,exec10 as X10,exec11 as Y,exec13 as E
# sự kiện đầu tiên trong nhật ký thật của vết mới mà KHÔNG cách chọn ngưỡng nào giải thích được: khác ở đâu?
src=E.SRC.split('def main():')[0]+'''
for j in json.load(sys.stdin):
    G,ns=build(j['code']);box,_=learn(G,ns,j['s0h'],j['H'],{});s=copy.deepcopy(j['s0']);r=None
    for e in j['E']:
        if e['writer'] not in('user','agent'):
            O=outs(G,ns,e,s,box,3000);key=json.dumps(sorted(map(json.dumps,e['writes'])));ok=[b for k,W,b in O if k==key]
            if ok:box=hull(ok)
            else:
                T={tuple(q[:3]):q[3] for q in e['writes']};b=min(((sum(T.get(k)!=v for k,v in A.items())+sum(k not in A for k in T)),i) for i,A in enumerate([{tuple(q[:3]):q[3] for q in W} for k,W,_ in O if W is not None]));A=[{tuple(q[:3]):q[3] for q in W} for k,W,_ in O if W is not None][b[1]];r=[e['writer'],sorted({(k[2],str(T.get(k)) if k[2]=='status' else '',str(A.get(k)) if k[2]=='status' else '') for k in set(T)|set(A) if T.get(k)!=A.get(k)})];break
        put(s,e['writes'])
    print(json.dumps(r))
'''
Z=[z for z in map(json.loads,open(X10.F)) if z['arm']=='PROG' and z['khop']];J=[];K=[]
for z in Z:
    w=X10.clean(X10.world(z['seed']));P=X10.rules(z['seed'])[0]
    for v in range(20):
        q=E.nw(P,7000+v);J.append(dict(code=Y.inst(Y.code(z)),s0h=w['s0'],H=w['E'],s0=q['s0'],E=q['E']));K.append(z['seed'])
r=E.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',src],input=json.dumps(J),capture_output=True,text=True);R=[json.loads(l) for l in r.stdout.splitlines()];print(len(R),r.stderr[-200:])
for k,n in collections.Counter(json.dumps(x,ensure_ascii=False) for x in R).most_common(14):print(n,k)

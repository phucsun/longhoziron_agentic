"""EXEC-13b (THĂM DÒ, sau Codex 85): cài đặt đã sửa + đối chứng 'học lại ngưỡng, chạy một nghiệm'. python3 exec13b.py P T dev|conf | an"""
import sys,json,ast,collections,random
import exec13 as E,exec8 as X,exec9 as X9,exec10 as X10,exec11 as Y
E.SRC=open(X.H+'/setexec2.py').read()
def ops(c):return {n.args[0].value:n.args[3].value for n in ast.walk(ast.parse(c)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='__g'}
def go(p,T,w):
    if w=='dev':
        Z=[z|dict(n=60) for z in map(json.loads,open(X.F)) if z['arm'] in('PROG','CODE') and z['khop']]+[z for z in map(json.loads,open(X9.F)) if z['arm'] in('PROG','PROG_H') and z.get('khop')]
        it=[(i,z,X.world(z['seed']) if z['n']==60 else X9.world(z['seed'],z['n']),X.TRUE,5000) for i,z in enumerate(Z)]
    else:it=[(i,z,X10.clean(X10.world(z['seed'])),X10.rules(z['seed'])[0],7000) for i,z in enumerate([z for z in map(json.loads,open(X10.F)) if z['arm']=='PROG' and z['khop']])]
    for i,z,h,P,b in it:
        if i%int(T)!=int(p):continue
        c=Y.inst(Y.code(z));J=[]
        for j in range(20):v=E.nw(P,b+j);J.append(dict(code=c,ops=ops(c),hist=[[h['s0'],h['E']]],s0=v['s0'],E=v['E'],rt=v['rt'],skip=[e['id'] for e in v['E'] if e['writer']=='agent']))
        for j,r in enumerate(E.srun(J)):print(json.dumps(dict(prog=i,n=z.get('n',60),seed=z['seed'],v=j)|r),flush=True)
def an():
    for w in('dev','conf'):
        R=[json.loads(l) for l in open(f'ep13b_{w}.jsonl')];O={(z['prog'],z['v']):z for z in map(json.loads,open(f'ep13_{w}.jsonl'))};N=len(R);S=lambda r:r['n']==1 and not r['bad'] and not r['badq']
        print(w,N,'| lệch so với cài cũ (n, badq):',sum((r['n'],bool(r['badq']))!=(O[r['prog'],r['v']]['set_own']['n'],bool(O[r['prog'],r['v']]['set_own']['badq'])) for r in R))
        print('  chạy theo tập: nhận',sum(map(S,R)),'sai',sum(S(r) and not r['ok'] for r in R),'| không bị bác',sum(not r['badq'] and not r['bad'] for r in R),'tập chứa đúng trạng thái thật',sum(r.get('chua',0) for r in R if not r['badq'] and not r['bad']))
        for m in('gan','giua'):
            A=[r for r in R if r[m][0]];e=[r for r in A if not r[m][1]];print('  một nghiệm',m,': nhận',len(A),'sai',len(e),'đúng',len(A)-len(e),'| sai trong ca tập từ chối',sum(not S(r) for r in e),'| sai theo hạt',dict(collections.Counter(r['seed'] for r in e)))
            g=collections.defaultdict(list)
            for r in R:g[r['seed'],r['n'] if w=='dev' else 0,r['v']].append(r)
            ks=sorted({k[:2] for k in g});q=random.Random(0);D=[]
            for _ in range(2000):
                vb=q.choices(range(20),k=20);L=[r for k in q.choices(ks,k=len(ks)) for v in vb for r in g[(*k,v)]];a=[r for r in L if r[m][0]];D.append(100*sum(not r[m][1] for r in a)/max(1,len(a)))
            D.sort();print('     tỉ lệ sai %.1f%% [%.1f;%.1f]'%(100*len(e)/max(1,len(A)),D[50],D[1949]))
if __name__=='__main__':an() if sys.argv[1]=='an' else go(*sys.argv[1:])

"""EXEC-27, không gọi model. Giá trị sửa lỗi khi được hỏi b lần gọi (GIẢ LẬP: môi trường chạy thử bên ghi thật trên trạng thái phản thực đang có), và bootstrap theo cơ chế.
python3 ghep/hoi.py      (tập phát triển; EXEC27=xacnhan cho tập xác nhận)"""
import sys,os,json,random,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import that,chamdoi as K,it_ct as I,cham as C,doi
from cham import X
from hoi_v1 import same
from concurrent.futures import ProcessPoolExecutor
fl,H,J,g=C.fl,C.H,C.J,K.g
SIM='''import json,sys,copy
d=json.load(sys.stdin);h={};t={};exec(d["h"],h);exec(d["t"],t);memo={}
def put(s,W):
    for a,i,f,v in W:s.setdefault(a,{}).setdefault(i,{})[f]=v
o=[]
for Q in d["Q"]:
    k=json.dumps(sorted(Q))
    if k not in memo:
        s=copy.deepcopy(d["s0"]);Q=set(Q)
        for e in d["E"]:
            w=e["writer"]
            if w=="agent":continue
            if w=="user":i=e["input"];put(s,[[i["table"],i["id"],i["field"],i["value"]]]);continue
            put(s,(t if e["id"] in Q else h)[w](copy.deepcopy(s),dict(id=e["id"],writer=w,input=copy.deepcopy(e["input"]))))
        memo[k]=s
    o.append(memo[k])
print(json.dumps(o))'''
def mophong(h,t,w,Q):
    r=X.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',SIM],input=json.dumps(dict(h=h,t=t,s0=w['s0'],E=w['E'],Q=Q)),capture_output=True,text=True,timeout=100);assert not r.returncode,r.stderr[-300:];return json.loads(r.stdout)
BB=(0,1,2,3,5);RT=20
def one(q):
    cd,s=q;w=J(I.ca(s,cd));cur,rt,P,sp=K.ca(cd,s);h=doi.h0(s,cd);z=K.Z[cd,s];ev={e['id']:e for e in w['E']};T=that.code(s)
    co=lambda n:[p['code'] for p in z[n]['ps'] if p['khop'] and 'code' in p];ind=[C.M.Y.code(doi.Z0[s,cd,k]) for k in(1,2) if doi.Z0[s,cd,k]['khop']]
    ind+=[doi.PY.findall(z['IND3']['turns'][-1])[-1]] if z['IND3']['ps'][0]['khop'] else []
    B=doi.vet(h,w)[1];ct={c['id']:c['ct'] for c in doi.chungthuc(h,w)};calls=[(b['w'],b['s'],dict(id=b['id'],writer=b['w'],input=ev[b['id']]['input'])) for b in B];base=[sorted(map(json.dumps,b['W'])) for b in B];D={}
    for n,cs in(('độc lập (3)',ind),('đa dạng (3)',co('DIV')),('có đích (3)',co('TGT'))):R=same(cs,calls);D[n]={b['id']:sum(r[i]!=base[i] for r in R)/max(1,len(R)) for i,b in enumerate(B)}
    ids=[b['id'] for b in B if b['id'] in ct];sai=same([T],calls)[0];lech={b['id'] for i,b in enumerate(B) if sai[i]!=base[i]}
    F={'ngẫu nhiên':lambda i:0,'theo thời gian, sớm trước':lambda i:-i,'chứng thực':lambda i:-ct[i],'độc lập (3)':lambda i:D['độc lập (3)'][i],'đa dạng (3)':lambda i:D['đa dạng (3)'][i],'có đích (3)':lambda i:D['có đích (3)'][i],'chứng thực, rồi có đích':lambda i:(-ct[i],D['có đích (3)'][i]),'có đích, rồi chứng thực':lambda i:(D['có đích (3)'][i],-ct[i]),'ORACLE: lần gọi h0 sai, sớm trước':lambda i:(i in lech,-i)}
    Q=[];rg=random.Random(s)
    for n,f in F.items():
        for _ in range(RT):o=sorted(ids,key=lambda i:rg.random());o.sort(key=f,reverse=True);Q+=[o[:b] for b in BB]
    Q.append(ids);r=[H(fl(x),rt) for x in mophong(h,T,w,Q)];assert H(fl(mophong(T,T,w,[[]])[0]),rt)==0 and r[0]==H(P['một chương trình'][0][0],rt);O={}
    for a,n in enumerate(F):O[n]=[sum(r[a*RT*5+t*5+b] for t in range(RT))/RT for b in range(5)]
    O['hỏi mọi lần gọi đổi']=[r[-1]]*5;return cd,s,H(cur,rt),O,len(ids),len(lech&set(ids)),len(lech-set(ids))
CAP=(('chứng thực','độc lập (3)'),('chứng thực','đa dạng (3)'),('chứng thực','có đích (3)'),('chứng thực','ngẫu nhiên'),('chứng thực','theo thời gian, sớm trước'),('có đích (3)','độc lập (3)'),('chứng thực, rồi có đích','chứng thực'))
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:R=list(ex.map(one,[(cd,s) for cd in('ca','sau') for s in I.SD]))
    for cd in('ca','sau'):
        Q=[r for r in R if r[0]==cd];q={r[1]:r for r in Q};S=list(q);print('\n##',cd,'|',len(S),'cơ chế, ô hư hại',sum(r[2] for r in Q),'| số lần gọi đổi TB',round(sum(r[4] for r in Q)/len(Q),1),'| h0 sai trên cùng đầu vào: trong nhóm đổi',sum(r[5] for r in Q),'ngoài nhóm đổi',sum(r[6] for r in Q));print('ô còn sai sau khi hỏi 0/1/2/3/5 lần, tổng')
        for n in Q[0][3]:print(f'   {n:36s}',[round(sum(r[3][n][b] for r in Q),1) for b in range(5)])
        rb=random.Random(1);BQ=[rb.choices(S,k=len(S)) for _ in range(1000)];go=lambda ss,n:100*(1-sum(sum(q[x][3][n][1:4])/3 for x in ss)/sum(q[x][2] for x in ss));print('gỡ hư hại TB khi hỏi 1-3 lần (%), hiệu ghép cặp:')
        for a,b in CAP:v=sorted(go(x,a)-go(x,b) for x in BQ);print(f'   {a} {go(S,a):.1f} − {b} {go(S,b):.1f} = {go(S,a)-go(S,b):.1f} [{v[25]:.1f};{v[974]:.1f}]')
        L=collections.defaultdict(list)
        for s in S:
            cur,rt,P,sp=K.ca(cd,s);h=P['một chương trình'][0][0]
            for k in set(cur)|set(h):
                if g(h,k)!=g(cur,k):
                    d={n:sum(g(r,k)==g(h,k) for r in P[n][0])/len(P[n][0]) for n in('độc lập, 4','đa dạng (h0+3)','có đích (h0+3)')};c=sp.get(k,99);L[s].append((g(h,k)!=g(rt,k),dict(d,**{'chứng thực':c,'có đích + chứng thực':(d['có đích (h0+3)'],c)})))
        def rr(ss,n,cov):
            G=collections.defaultdict(list)
            for s in ss:
                for e,d in L[s]:G[d[n]].append(e)
            m=cov*sum(map(len,G.values()));x=0;tot=m
            for u in sorted(G,reverse=True):
                b=G[u];y=min(len(b),m);x+=y*sum(b)/len(b);m-=y
                if m<=0:break
            return 100*x/tot
        for cov in(.5,.75):
            print(f'rủi ro % tại độ phủ {cov:.0%}:',{n:round(rr(S,n,cov),1) for n in L[S[0]][0][1]})
            for a,b in(('có đích (h0+3)','độc lập, 4'),('chứng thực','độc lập, 4'),('có đích + chứng thực','độc lập, 4'),('có đích + chứng thực','chứng thực')):v=sorted(rr(x,a,cov)-rr(x,b,cov) for x in BQ);print(f'   {a} − {b}: {rr(S,a,cov)-rr(S,b,cov):.1f} [{v[25]:.1f};{v[974]:.1f}]')

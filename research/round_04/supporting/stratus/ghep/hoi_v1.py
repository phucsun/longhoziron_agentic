"""EXEC-27 phát triển, không gọi model. (1) bootstrap theo cơ chế cho rủi ro-độ phủ; (2) giá trị sửa lỗi: được hỏi b lần gọi (môi trường chạy thử bên ghi thật trên đúng trạng thái phản thực; GIẢ LẬP), cách nào chọn đúng lần gọi. python3 ghep/hoi.py"""
import sys,os,json,random,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chamdoi as K,it_ct as I,cham as C,doi,may
from cham import X
from concurrent.futures import ProcessPoolExecutor
fl,H,J,g=C.fl,C.H,C.J,K.g
SAME='''import json,sys,copy
d=json.load(sys.stdin);o=[]
for c in d["codes"]:
    g={};exec(c,g);r=[]
    for w,s,e in d["calls"]:
        try:r.append(sorted(json.dumps(list(q)) for q in g[w](copy.deepcopy(s),copy.deepcopy(e))))
        except Exception:r.append(None)
    o.append(r)
print(json.dumps(o))'''
def same(codes,calls):
    r=X.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',SAME],input=json.dumps(dict(codes=codes,calls=calls)),capture_output=True,text=True,timeout=60);assert not r.returncode,r.stderr[-300:];return json.loads(r.stdout)
def one(q):
    cd,s=q;w=J(I.ca(s,cd));cur,rt,P,sp=K.ca(cd,s);h=doi.h0(s,cd);z=K.Z[cd,s];Pr=C.M.rules(s)[0];ev={e['id']:e for e in w['E']}
    co=lambda n:[p['code'] for p in z[n]['ps'] if p['khop'] and 'code' in p];ind=[C.M.Y.code(doi.Z0[s,cd,k]) for k in(1,2) if doi.Z0[s,cd,k]['khop']]
    # IND3 lưu lượt trả lời, lấy mã cuối
    ind+=[doi.PY.findall(z['IND3']['turns'][-1])[-1]] if z['IND3']['ps'][0]['khop'] else []
    B=doi.vet(h,w)[1];ct={c['id']:c['ct'] for c in doi.chungthuc(h,w)};calls=[(b['w'],b['s'],dict(id=b['id'],writer=b['w'],input=ev[b['id']]['input'])) for b in B];D={}
    base=[sorted(map(json.dumps,b['W'])) for b in B]
    for n,cs in(('độc lập (3)',ind),('đa dạng (3)',co('DIV')),('có đích (3)',co('TGT'))):R=same(cs,calls);D[n]={b['id']:sum(r[i]!=base[i] for r in R)/max(1,len(R)) for i,b in enumerate(B)}
    kh=same([h],[(b['w'],b['s'],dict(id=b['id'],writer=b['w'],input=ev[b['id']]['input'])) for b in B]);assert kh[0]==base
    sua=[b['id'] for b in B if b['id'] in ct];rg=random.Random(s);ran=[rg.random() for _ in B];rr={b['id']:x for b,x in zip(B,ran)}
    F={'ngẫu nhiên':lambda i:rr[i],'chứng thực':lambda i:(-ct[i],rr[i]),'độc lập (3)':lambda i:(D['độc lập (3)'][i],rr[i]),'đa dạng (3)':lambda i:(D['đa dạng (3)'][i],rr[i]),'có đích (3)':lambda i:(D['có đích (3)'][i],rr[i]),'có đích, rồi chứng thực':lambda i:(D['có đích (3)'][i],-ct[i],rr[i]),'chứng thực, rồi có đích':lambda i:(-ct[i],D['có đích (3)'][i],rr[i])}
    def chay(hoi):
        """chạy lại bằng h0, riêng các lần gọi được hỏi dùng bên ghi thật tại trạng thái phản thực hiện có"""
        t=J(w['s0'])
        for e in w['E']:
            u=e['writer']
            if u=='agent':continue
            if u=='user':i=e['input'];may.put(t,[[i['table'],i['id'],i['field'],i['value']]]);continue
            if e['id'] in hoi:W=J([list(q) for q in Pr[u](J(t),e)])
            else:W=[json.loads(q) for q in same([h],[(u,t,dict(id=e['id'],writer=u,input=e['input']))])[0][0]]
            may.put(t,W)
        return H(fl(t),rt)
    O={}
    for n,f in F.items():
        od=sorted(sua,key=f,reverse=True);O[n]=[chay(set(od[:b])) for b in(0,1,2,3,5)]
    O['ORACLE: hỏi mọi lần gọi đổi']=[chay(set(sua))]*5
    return cd,s,H(cur,rt),O,len(sua)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:R=list(ex.map(one,[(cd,s) for cd in('ca','sau') for s in range(1300,1312)]))
    for cd in('ca','sau'):
        Q=[r for r in R if r[0]==cd];can=sum(r[2] for r in Q);print(cd,'| số lần gọi đổi TB',round(sum(r[4] for r in Q)/12,1),'| ô còn sai sau khi hỏi 0/1/2/3/5 lần (tổng 12 ca)')
        for n in Q[0][3]:print(f'   {n:28s}',[sum(r[3][n][b] for r in Q) for b in range(5)])
        # bootstrap rủi ro tại độ phủ cố định
        A={s:K.ca(cd,s) for s in range(1300,1312)};L=collections.defaultdict(list)
        for s,(cur,rt,P,sp) in A.items():
            h=P['một chương trình'][0][0]
            for k in set(cur)|set(h):
                if g(h,k)!=g(cur,k):
                    d={n:sum(g(r,k)==g(h,k) for r in P[n][0])/len(P[n][0]) for n in('độc lập, 4','đa dạng (h0+3)','có đích (h0+3)')};c=sp.get(k,99);L[s].append((g(h,k)!=g(rt,k),dict(d,**{'chứng thực':c,'có đích + chứng thực':(d['có đích (h0+3)'],c)})))
        def rr(ss,n,cov):
            G=collections.defaultdict(list)
            for s in ss:
                for e,d in L[s]:G[d[n]].append(e)
            m=cov*sum(map(len,G.values()));x=0;tot=m
            for q in sorted(G,reverse=True):
                b=G[q];y=min(len(b),m);x+=y*sum(b)/len(b);m-=y
                if m<=0:break
            return 100*x/tot
        S=list(L);rg=random.Random(0);BS=[rg.choices(S,k=len(S)) for _ in range(1000)]
        for cov in(.5,.75):
            print(f'   rủi ro % tại độ phủ {cov:.0%}:',{n:round(rr(S,n,cov),1) for n in L[S[0]][0][1]});
            for a,b in(('có đích (h0+3)','độc lập, 4'),('có đích (h0+3)','đa dạng (h0+3)'),('có đích (h0+3)','chứng thực'),('chứng thực','độc lập, 4'),('có đích + chứng thực','độc lập, 4'),('có đích + chứng thực','chứng thực')):v=sorted(rr(q,a,cov)-rr(q,b,cov) for q in BS);print(f'      {a} − {b}: {rr(S,a,cov)-rr(S,b,cov):.1f} [{v[25]:.1f};{v[974]:.1f}]')
    print('CHỌN theo ca:',{(z['cd'] if 0 else k):[K.Z[k][n]['dung'] for n in('CHON0','CHON1')] for k in K.Z if 'CHON0' in K.Z[k]})
    print('MENU: ô sai theo ca, bản thường k=0 -> có thực đơn:',{k:(H(fl(doi.Z0[k[1],k[0],0]['r']),K.ca(*k)[1]),H(fl(K.Z[k]['MENU']['ps'][0]['r']),K.ca(*k)[1])) for k in sorted(K.Z)})

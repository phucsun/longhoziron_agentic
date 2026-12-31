"""Cấu trúc khác biệt đề xuất (TRỘI) - đa số - một chương trình LLM trên EXEC-26 (đã khoá; đây là chẩn đoán SAU khi xem, không đổi kết luận).
python3 arch/khacbiet.py TT24 TT25 N"""
import sys,os,glob,random,collections,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dabo as B
K,A,N,P,DA=B.K,B.A,B.N,B.P,B.DA
def one(a):
    p,f=a;D=A.load(f);ks={(d['seed'],d['v']) for d in D};z={(d['seed'],d['v']):d for g in glob.glob(p+'*.pkl') for d in A.load(g) if (d['seed'],d['v']) in ks};L=[];C=[]
    for d in D:
        q=K.case(z[d['seed'],d['v']],d,random.Random(0));cur,rt,Y=q['cur'],q['rt'],q['Y'];G=collections.defaultdict(list)
        for g,kk in q['G'].items():G[q['fd'](g)]+=kk
        mot=z[d['seed'],d['v']]['r']['mot'][0];ms={**cur,**{tuple(x[:3]):x[3] for x in mot[0]}} if mot else None
        for g,kk in G.items():
            v=lambda s:tuple(s.get(k,N) for k in kk);t,c=v(rt),v(cur);Z=[v(y) for y in Y];o,m=v(q['out'][P][0]),v(q['out'][DA][0]);nz=[x for x in Z if K.TOP not in x]
            loai='không có mẫu' if not Z else 'mọi mẫu có TOP' if not nz else 'một phần mẫu có TOP' if len(nz)<len(Z) else 'nhất trí' if len(set(Z))==1 else 'không nhất trí'
            ft=sum(K.TOP in x for x in Z)/max(1,len(Z));cn=collections.Counter(nz)
            L.append(dict(seed=d['seed'],v=d['v'],loai=loai,can=K.H(c,t),con=K.H(o,t),con_ds=K.H(m,t),con_llm=K.H(v(ms),t) if ms else K.H(c,t),co=t in nz,ft=ft,nkhac=len(cn),mode_nz=K.H(cn.most_common(1)[0][0],t) if cn else K.H(c,t),oTOP=sum(any(x[i]==K.TOP for x in Z) for i in range(len(kk))),n=len(kk),
              cell=sum((collections.Counter(x[i] for x in Z).most_common(1)[0][0] if Z and collections.Counter(x[i] for x in Z).most_common(1)[0][0]!=K.TOP else c[i])!=t[i] for i in range(len(kk)))))
        # nhất quán toàn cục: có MỘT cơ chế trong V sinh ra mọi nhóm đã sửa không
        def tc(m):
            S=q['out'][m][0];sua=[kk for kk in G.values() if any(S.get(k,N)!=cur.get(k,N) for k in kk)];return len(sua),any(all(all(y.get(k,N)==S.get(k,N) for k in kk) for kk in sua) for y in Y)
        C.append(dict(seed=d['seed'],v=d['v'],troi=tc(P),ds=tc(DA)))
    return L,C
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    L=[];C=[]
    with ProcessPoolExecutor(int(sys.argv[3])) as ex:
        for l,c in ex.map(one,[(sys.argv[1],f) for f in sorted(glob.glob(sys.argv[2]+'*.pkl'))]):L+=l;C+=c
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'khacbiet.jsonl'),'w').write('\n'.join(map(json.dumps,L)))
    s=lambda X,k:sum(x[k] for x in X);print('ô hư hại',s(L,'can'),'| còn lại: trội',s(L,'con'),'đa số',s(L,'con_ds'),'một chương trình LLM',s(L,'con_llm'),'| nhóm có hư hại',sum(x['can']>0 for x in L))
    print('loại nhóm (theo tập cơ chế V) | nhóm | ô hư hại | còn: trội | đa số | LLM | mode của mẫu không TOP | mode từng ô | nhóm có đáp án đúng trong mẫu')
    for t in('không có mẫu','mọi mẫu có TOP','một phần mẫu có TOP','nhất trí','không nhất trí'):
        X=[x for x in L if x['loai']==t and (x['can'] or x['con'] or x['con_ds'])];print(f"{t:22s}|",len(X),'|',s(X,'can'),'|',s(X,'con'),'|',s(X,'con_ds'),'|',s(X,'con_llm'),'|',s(X,'mode_nz'),'|',s(X,'cell'),'|',s(X,'co'))
    X=[x for x in L if x['loai']=='một phần mẫu có TOP' and x['can']];print('nhóm một phần TOP: tỉ lệ mẫu có TOP, tứ phân vị',[round(sorted(x['ft'] for x in X)[int(q*(len(X)-1))],2) for q in(0,.25,.5,.75,1)])
    print('nhất quán toàn cục (một cơ chế trong V giải thích mọi nhóm đã sửa): trội',sum(c['troi'][1] for c in C),'đa số',sum(c['ds'][1] for c in C),'/',len(C))

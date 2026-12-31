"""Mốc công bằng: trần k vòng rồi mở n đoạn lúc kết luận (BM25 câu hỏi+mảnh; hoặc đoạn điểm cao chưa xem của các truy vấn đã hỏi + biên). So V3 ở cùng tiết kiệm. Chỉ mở ở câu BỊ CẮT."""
from guard_log import *
def capo(x,i,k,mode,n=3):
    e=min(k,len(x['R']));M=set();ix=IX[i]
    if e<len(x['R']):
        S=set().union(set(),*[r['led'] for r in x['R'][:e]]);t=txt(x['R'][:e])
        if mode=='bm25':M=set(rk(ix,x['q']+' '+t,[j for j in range(ix.N) if j not in S])[:n])
        else:J=[j for r in reversed(x['R'][:e]) for j in r['hot'] if j not in S]+rk(ix,x['q'],frontier(ix,x['q']+' '+t,S,TT[i]));M=set(list(dict.fromkeys(J))[:n])
    return e,M
for f in('e2.jsonl','e2s.jsonl'):
    T=traj(f);I=list(T);print('\n==',f)
    def row(g):
        o={}
        for i,x in T.items():
            e,M=g(x,i);S=set().union(set(),*[r['led'] for r in x['R'][:e]]);late=set().union(set(),*[r['led'] for r in x['R'][e:]]);o[i]=(len(x['R']),e,int(bool((late-S-M)&GO[i])),len(M))
        return o
    sv=lambda o,J:100*(1-sum(o[i][1] for i in J)/sum(o[i][0] for i in J));ls=lambda o,J:100*sum(o[i][2] for i in J)/len(J)
    V={k:row(lambda x,i:cut(x,i,('v3',k))) for k in(1,2)}
    for mode,n in(('bm25',3),('bm25',5),('biên+điểm cao',3),('biên+điểm cao',5)):
        C={k:row(lambda x,i:capo(x,i,k,mode,n)) for k in range(1,17)}
        def at(s,J):
            P=sorted((sv(C[k],J),ls(C[k],J)) for k in C)
            for (a,b),(d,e) in zip(P,P[1:]):
                if a<=s<=d:return b+(e-b)*(s-a)/max(1e-9,d-a)
            return P[-1][1]
        s=f'trần+mở {n} ({mode}):'+' '.join(f'T{k} {sv(C[k],I):.0f}%/{ls(C[k],I):.1f}' for k in(3,4,5,6,8))
        for k in V:
            d=lambda J:ls(V[k],J)-at(sv(V[k],J),J);R=random.Random(2);z=sorted(d(R.choices(I,k=256)) for _ in range(400));s+=f' | V3 K={k} {sv(V[k],I):.0f}%/{ls(V[k],I):.1f}: {d(I):+.1f} [{z[10]:+.1f};{z[-11]:+.1f}]'
        print(s)

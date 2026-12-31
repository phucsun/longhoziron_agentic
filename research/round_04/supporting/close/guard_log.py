"""(1) Lúc trả lời: biên thực thể so với đối chứng CÙNG SỐ ĐOẠN (BM25 câu hỏi+mảnh; BM25 truy vấn cuối). (2) Luật đóng thêm biên, so trần vòng ở cùng mức tiết kiệm, bootstrap theo câu."""
from common_log import *
from frontier import titles,frontier,txt
import random
TT={i:titles(ix) for i,ix in IX.items()}
def rk(ix,q,J):s=ix(q);return sorted(J,key=lambda j:-s[j])
def cut(x,i,rule):
    kind,K=rule[:2];ix=IX[i];S=set();M=set();k=0
    for t,r in enumerate(x['R']):
        new=r['led']-S;S|=new
        if kind=='cap':
            if t+1==K:return t+1,M
            continue
        if new:k=0;continue
        J=[] if kind=='miss' else [j for j in r['hot'] if j not in M and j not in S or j in S and j not in M][:3]
        if kind=='v3':J=(J+[j for j in rk(ix,r['q'],frontier(ix,x['q']+' '+txt(x['R'][:t+1]),S|M,TT[i])) if j not in J])[:3]
        M|=set(J);k=0 if J else k+1
        if k==K:return t+1,M
    return len(x['R']),M
if __name__=='__main__':
    for f in('e2.jsonl','e2s.jsonl'):
        T=traj(f);print('\n==',f);c=dict(bien=0,q=0,last=0);n=sh=0
        for i,x in T.items():
            S=set().union(set(),*[a['led'] for a in x['R']]);ix=IX[i];F=rk(ix,x['q'],frontier(ix,x['q']+' '+txt(x['R']),S,TT[i]))[:3];miss=GO[i]-S;sh+=len(F)
            if not miss:continue
            n+=1;k=len(F);rest=[j for j in range(ix.N) if j not in S]
            c['bien']+=bool(miss&set(F));c['q']+=bool(k and miss&set(rk(ix,x['q']+' '+txt(x['R']),rest)[:k]));c['last']+=bool(k and miss&set(rk(ix,x['R'][-1]['q'] if x['R'] else x['q'],rest)[:k]))
        print(f'thiếu đoạn vàng lúc trả lời {n} câu; cùng số đoạn (TB {sh/256:.2f}/câu): biên {c["bien"]}, BM25(câu hỏi+mảnh) {c["q"]}, BM25(truy vấn cuối) {c["last"]}')
        def row(rule):
            o={}
            for i,x in T.items():
                e,M=cut(x,i,rule);S=set().union(set(),*[r['led'] for r in x['R'][:e]]);late=set().union(set(),*[r['led'] for r in x['R'][e:]]);o[i]=(len(x['R']),e,int(bool((late-S-M)&GO[i])),len(M))
            return o
        C={k:row(('cap',k)) for k in range(2,17)};I=list(T)
        def sv(o,J):return 100*(1-sum(o[i][1] for i in J)/sum(o[i][0] for i in J))
        def ls(o,J):return 100*sum(o[i][2] for i in J)/len(J)
        def capat(s,J):
            P=sorted((sv(C[k],J),ls(C[k],J)) for k in C)
            for (a,b),(d,e) in zip(P,P[1:]):
                if a<=s<=d:return b+(e-b)*(s-a)/max(1e-9,d-a)
            return P[-1][1]
        for nm,r in(('hụt 2',('miss',2)),('hụt 3',('miss',3)),('hụt 4',('miss',4)),('V2 K=1',('v2',1)),('V2 K=2',('v2',2)),('V3 (V2+biên) K=1',('v3',1)),('V3 K=2',('v3',2))):
            o=row(r);R=random.Random(1);d=lambda J:ls(o,J)-capat(sv(o,J),J);z=sorted(d(R.choices(I,k=256)) for _ in range(600));print(f'{nm:18s} bớt {sv(o,I):4.1f}% | mất nguồn {ls(o,I):.1f}% câu | trần cùng mức {capat(sv(o,I),I):.1f}% | chênh {d(I):+.1f} [{z[15]:+.1f};{z[-16]:+.1f}] | mở {sum(v[3] for v in o.values())/256:.1f} đoạn/câu')

"""Các loại tiến triển có thật sự khác nhau trên quỹ đạo không? Cả E2 và B1. 'Cùng nhu cầu' = tập đoạn điểm cao của hai truy vấn giao nhau >=1/2 (không dùng nhãn)."""
from common_log import *
from collections import Counter
from run import norm
from dissect import stop
jh=lambda a,b:len(set(a)&set(b))/max(1,len(set(a)|set(b)))
tok=lambda d:set(norm(str(d.get('evidence') or d.get('raw_response') or '')).split())
def steps(x,i):
    S=set();Q=[];o=[];prev=None;hs=[]
    for t,r in enumerate(x['R']):
        w=[tok(d) for d in r['found'].values()];nq=[a for a in w if len(a)>=3 and not any(len(a&b)>=.8*len(a) for b in Q)];Q+=nq;new=r['led']-S
        o.append(dict(t=t,src=bool(new),gold=bool(new&GO[i]),quote=bool(nq),same=prev is not None and jh(prev,r['hot'])>=.5,ever=any(jh(h,r['hot'])>=.5 for h in hs),left=not GO[i]<=S,unseen=bool(set(r['hot'])-S)));S|=new;prev=r['hot'];hs.append(r['hot'])
    return o
if __name__=='__main__':
    for f in('e2.jsonl','e2s.jsonl'):
        T=traj(f);A=[(i,s) for i,x in T.items() for s in steps(x,i)];n=len(A);print('\n==',f,n,'vòng');c=Counter((s['src'],s['gold'],s['quote']) for _,s in A)
        print('đoạn mới, trong đó đoạn vàng mới, câu trích mới:',{('mới' if a else 'cũ')+('+vàng' if b else '')+('+trích mới' if q else ''):v for (a,b,q),v in c.most_common()})
        ns=[s for _,s in A if s['src']];print(f'có đoạn mới nhưng KHÔNG phải đoạn vàng: {sum(not s["gold"] for s in ns)}/{len(ns)}; riêng từ vòng 3: {sum(not s["gold"] for s in ns if s["t"]>1)}/{sum(s["t"]>1 for s in ns)}')
        L=[s for _,s in A if s['t']>0];nul=[s for s in L if not s['src']];print(f'sau vòng 1: cùng nhu cầu vòng trước {sum(s["same"] for s in L)}/{len(L)}; vòng hụt mà nhu cầu đã từng hỏi {sum(s["ever"] for s in nul)}/{len(nul)}, vòng hụt nhu cầu MỚI {sum(not s["ever"] for s in nul)}')
        D={i:steps(x,i) for i,x in T.items()};h=lambda P,Z:f'{sum(any(z["gold"] for z in D[i][s["t"]+1:]) for i,s in P)}/{len(P)}={100*sum(any(z["gold"] for z in D[i][s["t"]+1:]) for i,s in P)/max(1,len(P)):.0f}%'
        N=[(i,s) for i,s in A if s['t']>0 and not s['src']];print('còn nhận đoạn vàng sau vòng hụt: nhu cầu cũ',h([z for z in N if z[1]['ever']],D),'| nhu cầu mới',h([z for z in N if not z[1]['ever']],D),'| còn đoạn điểm cao chưa có trong sổ',h([z for z in N if z[1]['unseen']],D),'| hết',h([z for z in N if not z[1]['unseen']],D))
        for nm,rule in(('V2 K=2',('v2',2,.7,3)),('V2 K=1',('v2',1,.7,3)),('V1 K=2',('v1',2,.7,3)),('hụt 2',('miss',2,0,0))):
            z=Counter();ex=[]
            for i in T:
                e,_,_=stop(T,i,rule);d=D[i]
                if e<len(d) and e>=2:
                    diff=jh(T[i]['R'][e-1]['hot'],T[i]['R'][e-2]['hot'])<.5;late=any(x['gold'] for x in d[e:]);z[('khác nhu cầu' if diff else 'cùng nhu cầu')+(' → còn vàng' if late else ' → hết')]+=1
                    if diff and late:ex.append(i)
            print(' ',nm,'hai vòng cuối lúc đóng:',dict(z),ex[:8])
        lg=[(i,sum(s['src'] and not s['gold'] for s in d[k:])) for i,d in D.items() for k in[max([s['t']+1 for s in d if s['gold']],default=0)] if len(d)-k>=4];print('≥4 vòng sau đoạn vàng cuối:',len(lg),'câu, trong đó vẫn thỉnh thoảng có đoạn mới vô ích:',sum(b>0 for _,b in lg))

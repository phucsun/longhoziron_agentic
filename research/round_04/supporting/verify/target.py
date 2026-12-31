"""Nhắm truy hồi vào đâu lúc sắp nhận đáp án? Cùng 5 đoạn, không gọi model. E2 và B1. Nhãn vàng chỉ để chấm.
Đo trên lượt trả lời: đủ đoạn vàng (mọi đoạn vàng hoặc đã trích, hoặc nằm trong 5 đoạn) và chuỗi đáp án vàng có mặt nguyên văn trong 5 đoạn+mảnh (chỉ câu không phải so sánh/có-không)."""
from srcbug import *
def rr(Q,ix,seen,n=5):   # xoay vòng: mỗi truy vấn con góp đoạn đứng đầu chưa có
    o=[];R=[[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if j not in seen and s[j]>0] for s in map(ix,Q)]
    for k in range(n):
        for r in R:
            c=[j for j in r if j not in o]
            if c and len(o)<n:o.append(c[0])
    return o
def bm(q,ix,seen,n=5):s=ix(q);return [j for j in sorted(range(ix.N),key=lambda j:-s[j]) if j not in seen][:n]
for f in('e2.jsonl','e2s.jsonl'):
    T=traj(f);res={};N=[0,0,0];ovl=0
    for i,t in T.items():
        if t['st']!='answered':continue
        ix=IX[i];L1=set().union(*[r['led'] for r in t['R']]);D=[(r['q'],d,strict_src(ix,d,int(k[6:]))) for r in t['R'] for k,d in r['found'].items()];L2=set().union(*[z for *_,z in D]) if D else set()
        q0=t['q'];an=' '.join(str(d.get('answer') or '') for _,d,_ in D);full=lambda d:str(d.get('evidence') or d.get('raw_response') or '')
        W=[]
        for r in t['R']:   # mỗi vòng = một mắt xích; chưa vững nếu không mảnh nào mà câu trích chứa chính đáp án con
            F=list(r['found'].values());v=[d for d in F if norm(str(d.get('answer') or '')) and norm(str(d.get('answer') or '')) in norm(full(d))]
            W.append((r['q']+' '+' '.join(str(d.get('answer') or '')[:120] for d in F),not v))
        weak=[q for q,u in W if u];pq=t['pred'] if len(t['pred'].split())<=12 else ''
        V={'ans/L cũ (DEV-1)':bm(q0+' '+an,ix,L1),'ans/L chặt':bm(q0+' '+an,ix,L2),'ans/không loại':bm(q0+' '+an,ix,set()),'câu hỏi+đáp án cuối/chặt':bm(q0+' '+pq,ix,L2),'từng mắt xích/chặt':rr([q for q,_ in W][::-1] or [q0],ix,L2),'mắt xích yếu trước/chặt':rr(weak or [q0+' '+an],ix,L2),'ans3+mắt xích yếu2/chặt':(lambda a:a+rr(weak or [q0+' '+an],ix,L2|set(a),2))(bm(q0+' '+an,ix,L2,3))}
        miss=GO[i]-L2;g=[norm(x) for x in t['gold']];has=lambda J:any(f' {x} ' in f' {ix.n[j]} ' for x in g for j in J) or any(f' {x} ' in f' {norm(" ".join(full(d) for _,d,_ in D))} ' for x in g)
        gp=has(GO[i]);N[0]+=bool(miss);N[1]+=bool(miss) and not t['ok'];N[2]+=gp and not t['ok']
        for k,J in V.items():
            a=res.setdefault(k,[0,0,0,0]);a[0]+=bool(miss) and miss<=set(J);a[1]+=bool(miss) and not t['ok'] and miss<=set(J);a[2]+=gp and not t['ok'] and has(J);a[3]+=len(set(J)&L2)
    print(f'\n{f}: câu trả lời mà thiếu đoạn vàng (nguồn chặt) {N[0]}, trong đó đang sai {N[1]}; câu sai có chuỗi vàng trong đoạn vàng {N[2]}')
    for k,a in res.items():print(f'  {k:28s} đủ đoạn vàng {a[0]:3d} | trong câu sai {a[1]:2d} | câu sai có chuỗi đáp án trước mắt {a[2]:2d}')

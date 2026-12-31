"""Tra theo đáp án sắp nhận có củng cố đáp án sai không? Quỹ đạo THẬT E2 và B1, đáp án thật của lead (không dùng cầu nối vàng). Không gọi model.
Với mỗi lượt trả lời: 3 đoạn BM25(đáp án)+2 chung (last) · 5 chung (ans) · 5 đoạn chỉ theo đáp án. Tách theo đáp án đúng/sai và vai trò của đáp án.
vai trò (chỉ câu sai): 'cầu nối' = đáp án là tên/tiêu đề của một đoạn vàng; 'khác' = còn lại; 'dài' = >12 từ (last dùng đáp án con mới nhất)
ĐỦ: mọi đoạn vàng thiếu được đưa ra · CÓ ĐÁP ÁN VÀNG: chuỗi đáp án vàng xuất hiện trong 5 đoạn · CỦNG CỐ: đoạn đưa ra chứa đáp án sai mà không chứa đáp án vàng (tỉ lệ đoạn)"""
from ent import *
sys.path.insert(0,'../close');from common_log import traj,IX,GO
import loop
def role(t,i):
    p=norm(t['pred']);ti=set().union(*[loop.titles(IX[i])[j] for j in GO[i]])
    return 'đúng' if t['ok'] else 'sai: dài' if len(t['pred'].split())>12 else 'sai: cầu nối' if any(p and (p in x or x in p) for x in ti) else 'sai: khác'
for f in('e2.jsonl','e2s.jsonl'):
    Z={}
    for i,t in traj(f).items():
        if t['st']!='answered':continue
        ix=IX[i];S=set().union(*[x['led'] for x in t['R']]) if t['R'] else set();A=[str(d.get('answer'))[:120] for x in t['R'] for d in list(x['found'].values()) if d.get('answer')];p=t['pred'] if len(t['pred'].split())<=12 else ''
        g=bm(ix,t['q']+' '+' '.join(A),S);c=[p] if p else [a for a in A[::-1] if norm(a) not in('','unknown','none','null')][:1];V_={'chung':g,'last':V.entity(c,ix,S,g),'chỉ đáp án':bm(ix,c[0],S) if c else g};mi=GO[i]-S;G_=[norm(x) for x in t['gold']];pw=norm(c[0]) if c else ''
        for k,J in V_.items():
            z=Z.setdefault((role(t,i),k),[0]*6);h=lambda x,j:bool(x) and f' {x} ' in f' {ix.n[j]} '
            z[0]+=1;z[1]+=bool(mi);z[2]+=bool(mi) and mi<=set(J);z[3]+=any(h(x,j) for x in G_ for j in J);z[4]+=sum(h(pw,j) and not any(h(x,j) for x in G_) for j in J);z[5]+=len(J)
    print(f)
    for r in('đúng','sai: cầu nối','sai: khác','sai: dài'):
        for k in('chung','last','chỉ đáp án'):
            if (r,k) in Z:z=Z[r,k];print(f'  {r:13s} {k:10s} n {z[0]:3d} | thiếu nguồn {z[1]:2d}, bù ĐỦ {z[2]:2d} | có đáp án vàng trước mắt {z[3]:3d} | đoạn chỉ chứa đáp án sai/đang giữ {100*z[4]/z[5]:.0f}%')

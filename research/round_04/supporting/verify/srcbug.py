"""Hàm src() (trùng >=1 chuỗi 5 từ) gán nhầm bao nhiêu đoạn? So với bản chặt: đoạn chứa >=60% chuỗi 5 từ của câu trích, hoặc trọn một câu trích con >=8 từ. Không gọi model."""
import sys,re;sys.path.insert(0,'../close')
from common_log import *
from run import norm
def strict_src(ix,d,c):
    e=str(d.get('evidence') or d.get('raw_response') or '');J=[j for j,(k,_) in enumerate(ix.fl) if k==c];w=norm(e).split()
    G=[' '.join(w[i:i+5]) for i in range(len(w)-4)] or ([' '.join(w)] if len(w)>2 else [])
    if not G:return set()
    cov={j:sum(f' {g} ' in f' {ix.n[j]} ' for g in G)/len(G) for j in J};seg=[norm(s) for s in re.split(r'\.\.\.|…|(?<=[.!?])["\s]+|"\s*[,;]?\s*"',e)]
    return {j for j in J if cov[j]>=.6 or any(len(s.split())>=8 and f' {s} ' in f' {ix.n[j]} ' for s in seg)}
if __name__=='__main__':
  for f in('e2.jsonl','e2s.jsonl'):
    T=traj(f);a=b=ng=fr=0;bad=[];none=0
    for i,t in T.items():
        ix=IX[i];L1=set();L2=set()
        for r in t['R']:
            for k,d in r['found'].items():
                s=L.IX.src(ix,d,int(k[6:]));z=strict_src(ix,d,int(k[6:]));L1|=s;L2|=z;none+=bool(s) and not z
        x=L1-L2;a+=len(L1);b+=len(x);g=x&GO[i];ng+=len(g);fr+=bool(g)
        if g and t['st']=='answered' and not t['ok']:bad.append(i)
    print(f,'đoạn trong sổ',a,'| gán nhầm',b,f'({100*b/a:.0f}%) | là đoạn vàng {ng} ở {fr} câu | câu trả lời sai có đoạn vàng bị coi là đã xem',len(bad),bad,'| mảnh mất hết nguồn ở bản chặt',none)

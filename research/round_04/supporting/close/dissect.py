"""V1 -> V2: tách 'chậm lại' khỏi 'đã xem nguồn', và mặt Pareto. Cắt cụt quỹ đạo thật; đoạn mở coi là 'đã thấy' chỉ ở cột riêng. python3 dissect.py"""
from common_log import *
def stop(T,i,rule):
    """trả (điểm cắt, đoạn đã mở, lịch sử)"""
    R=T[i]['R'];S=set();M=set();k=0;op=0
    kind,K,th,mx=rule
    for t,r in enumerate(R):
        new=r['led']-S;S|=new
        if kind=='cap':
            if t+1==K:return t+1,M,op
            continue
        if new:k=0;continue
        if kind=='miss':k+=1
        else:
            J=[j for j in r['hot'] if r['s'][j]>=th and j not in M and (kind!='v1' or j in S)][:mx];M|=set(J);op+=len(J)
            k=0 if J else k+1
        if k==K:return t+1,M,op
    return len(R),M,op
def ev(T,rule,I=None):
    a=b=lost=okl=lost2=ok2=op=tk=n=0;IDs=[]
    for i in(I or T):
        e,M,o=stop(T,i,rule);R=T[i]['R'];N=len(R);a+=N;b+=e;op+=o;tk+=sum(len(IX[i].P[j])/3.75 for j in M);n+=e<N
        S=set().union(set(),*[r['led'] for r in R[:e]]);d=(set().union(set(),*[r['led'] for r in R[e:]])-S)&GO[i]
        if d:lost+=1;okl+=T[i]['ok'];
        if d-M:lost2+=1;ok2+=T[i]['ok'];IDs.append(i)
    return dict(save=100*(1-b/a),n=n,lost_time=lost,ok_time=okl,lost=lost2,ok=ok2,open=op,tok=tk/len(I or T),ids=IDs)
if __name__=='__main__':
    for f in('e2.jsonl','e2s.jsonl'):
        T=traj(f);print('\n==',f,'câu',len(T),'vòng',sum(len(x['R']) for x in T.values()));print(f'{"luật":26s} bớt%  đóng | mất nguồn nếu CHỈ tính thời điểm (đang đúng) | mất sau khi tính đoạn đã mở (đang đúng) | đoạn mở, token/câu')
        for n,r in [(f'trần {k}',('cap',k,0,0)) for k in(3,4,5,6,7,8,10)]+[(f'hụt {k}',('miss',k,0,0)) for k in(1,2,3,4,5,6)]+[(f'V1 K={k}',('v1',k,.7,3)) for k in(1,2,3)]+[(f'V2 K={k} th={th} mở≤{mx}',('v2',k,th,mx)) for k in(1,2,3) for th,mx in((.7,3),)]+[(f'V2 K={k} th={th} mở≤{mx}',('v2',k,th,mx)) for k in(1,2) for th,mx in((.5,3),(.7,1),(.7,5),(.5,5),(.85,3))]:
            x=ev(T,r);print(f'{n:26s} {x["save"]:4.0f}  {x["n"]:3d}   | {x["lost_time"]:3d} ({x["ok_time"]}) | {x["lost"]:3d} ({x["ok"]}) | {x["open"]:4d}, {x["tok"]:.0f}')

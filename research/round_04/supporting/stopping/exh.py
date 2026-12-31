"""Luật dừng 'cạn nguồn': dừng khi ≥m vòng liền không có đoạn mới VÀ mọi đoạn điểm ≥τ·max của truy vấn hiện tại đã có trong sổ. So với trần và đếm hụt ở CÙNG số vòng.
Hại = câu mất bằng chứng (đoạn vàng mới hoặc chuỗi đáp án tới sau lúc cắt); hại* = trong đó câu PARSER đang đúng. Cũng báo số câu đúng bị cắt sớm (chưa biết còn đúng không, cần ST-1). Thăm dò; τ=0,7 có sẵn từ RA."""
import json,re,random,os,sys
from levels_lib import has,cmpq
sys.path[:0]=['../arch_pilot'];cw=os.getcwd()
import p8_closed as P8
os.chdir(cw)
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))};E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};O=json.load(open('rounds.json'))
for o in O:
    e=E[o['id']];ix=P8.IX(CT[o['id']]);led=set();ev='';dry=0;cm=cmpq(o,e);o['z']=[]
    for t,r in enumerate(o['R']):
        S=ix(r['q']);m=max(S) or 1;n=set(r['led'])-led;led|=n;dry=0 if n else dry+1;ev+=' '.join(str(v.get('evidence'))+' '+str(v.get('answer')) for v in e['A']['rounds'][t]['found'].values())+' '
        o['z'].append(dict(dry=dry,left={x:any(S[j]>=x*m and j not in led for j in range(len(S))) for x in(.5,.6,.7,.8,.9)},g=len(led&set(o['g']))+(0 if cm else has(e['gold'],ev))))
json.dump({o['id']:[int(z['dry']>=1 and not z['left'][.7]) for z in o['z']] for o in O},open('exh_flags.json','w'))
def st(o,f):return next((t+1 for t in range(len(o['z'])) if f(o['z'][t],t+1)),len(o['z']))
R={f'trần {k}':lambda z,t,k=k:t>=k for k in range(2,14)}|{f'hụt {m}':lambda z,t,m=m:z['dry']>=m for m in range(1,7)}|{f'cạn τ={x} hụt {m}':lambda z,t,m=m,x=x:z['dry']>=m and not z['left'][x] for x in(.5,.6,.7,.8,.9) for m in(1,2,3)}|{f'cạn τ=0.7 hụt {m} hoặc trần {k}':lambda z,t,m=m,k=k:t>=k or z['dry']>=m and not z['left'][.7] for m in(1,2) for k in(6,8)}
Y={n:[(st(o,f),o) for o in O] for n,f in R.items()}
def do(n,I):
    X=[Y[n][i] for i in I];W=sum(len(o['z']) for _,o in X);h=[o for s,o in X if o['z'][-1]['g']>o['z'][s-1]['g']];return 100*(1-sum(s for s,_ in X)/W),100*len(h)/len(X),100*sum(o['strict'] for o in h)/len(X),100*sum(o['strict'] and s<len(o['z']) for s,o in X)/len(X)
A=range(len(O));print('luật                          | tiết kiệm vòng % | câu mất bằng chứng % | …đang đúng % | cắt câu đang đúng % || hai nửa (tiết kiệm/mất)')
for n in R:
    a=do(n,A);b,c=do(n,range(140)),do(n,range(140,256));print(f'{n:29s} | {a[0]:5.1f} | {a[1]:5.1f} | {a[2]:5.1f} | {a[3]:5.1f} || {b[0]:.0f}/{b[1]:.1f}  {c[0]:.0f}/{c[1]:.1f}')
def noi(P,x):
    P=sorted(P);L=[p for p in P if p[0]<=x];U=[p for p in P if p[0]>=x];return None if not L or not U else [L[-1][k]+(0 if U[0][0]==L[-1][0] else (x-L[-1][0])/(U[0][0]-L[-1][0]))*(U[0][k]-L[-1][k]) for k in(1,2,3)]
r=random.Random(0);BS=[r.choices(A,k=len(A)) for _ in range(300)]
print('\nChênh so với họ mốc ở CÙNG mức tiết kiệm (điểm %, âm là ít hại hơn): mất bằng chứng | cắt câu đang đúng')
for n in('cạn τ=0.7 hụt 1','cạn τ=0.7 hụt 2','cạn τ=0.7 hụt 3','cạn τ=0.6 hụt 1','cạn τ=0.8 hụt 1'):
    for fam in('trần','hụt'):
        def d(I):
            a=do(n,I);b=noi([do(q,I) for q in R if q.startswith(fam+' ')]+[(0,0,0,0)],a[0]);return b and (a[1]-b[0],a[3]-b[2])
        z=[x for x in map(d,BS) if x];u=d(A);q=[sorted(x[k] for x in z) for k in(0,1)];print(f'  {n} − {fam}:',' | '.join(f'{u[k]:+.1f} [{q[k][len(z)//40]:+.1f};{q[k][-len(z)//40]:+.1f}]' for k in(0,1)),'| hai nửa',[tuple(round(v,1) for v in d(I)) for I in(range(140),range(140,256))])

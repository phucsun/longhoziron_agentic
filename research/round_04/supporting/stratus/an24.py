"""Phân rã 51,9 -> 40,8 và hỏi: chọn t sớm nhất có tối ưu theo ĐÍCH CỐ ĐỊNH R(0) không? python3 an24.py TEP.pkl"""
import pickle,sys,collections,random
f=open(sys.argv[1],'rb');D=[]
while 1:
    try:D.append(pickle.load(f))
    except EOFError:break
N='∅';same=lambda a,b:a==b and type(a)==type(b) or a==b
TOT=sum(sum(d['cur'].get(k,N)!=d['rt'].get(k,N) for k in set(d['cur'])|set(d['rt'])) for d in D);print(len(D),'ca | hư hại',TOT)
A=collections.defaultdict(lambda:collections.defaultdict(int));why=collections.Counter();whyn=collections.Counter();sup=collections.Counter();byS=collections.defaultdict(lambda:collections.defaultdict(int));mono=collections.Counter();gapc=collections.Counter();q=random.Random(0)
for d in D:
    cp={tuple(a):tuple(b) for a,b in d['r']['comp']};cur,rt=d['cur'],d['rt'];T=d['r']['T'];com=lambda k:cp.get(k,k)
    KS=set(cur)|set(rt)|set().union(*d['TR']);G=collections.defaultdict(set)
    for k in KS:G[com(k)].add(k)
    dm=lambda S,g:sum(S.get(k,N)!=rt.get(k,N) for k in G[g]);D0={g:dm(cur,g) for g in G};act=[g for g in G if D0[g] or any(any(R.get(k,N)!=cur.get(k,N) for k in G[g]) for R in d['TR'])]
    byS[d['seed']]['hh']+=sum(D0.values())
    ok={}
    for m in('f5b','mien','mot'):
        ok[m]=[]
        for i,o in enumerate(d['r'][m]):
            if o is None:ok[m].append(None);continue
            bad={com(tuple(k)) for k in o[1]};S=dict(cur);S.update({tuple(x[:3]):x[3] for x in o[0]});ok[m].append((bad,S))
    for g in act:
        # đường cong độ xa đích theo t của thế giới THẬT
        c=[dm(R,g) for R in d['TR']];mono['tổng']+=1;mono['không đơn điệu (muộn hơn mà gần đích hơn)']+=any(c[a]>c[b] for a in range(len(c)) for b in range(a+1,len(c)));mono['có t mà R(t) xa đích hơn hiện tại']+=any(x>D0[g] for x in c)
        pk={}
        for m in ok:
            F=[i for i,x in enumerate(ok[m]) if x and g not in x[0]]
            if not F:A[m]['không t nào']+=1;continue
            r=[dm(ok[m][i][1],g) for i in F];pk[m]=F[0]
            for nm,v in(('sớm nhất',r[0]),('muộn nhất',r[-1]),('ngẫu nhiên',q.choice(r)),('tốt nhất (tiên tri)',min(r))):A[m][nm]+=D0[g]-v;byS[d['seed']][m,nm]+=D0[g]-v
            A[m]['nhóm mà sớm nhất kém tối ưu']+=r[0]>min(r);A[m]['nhóm sớm nhất làm hại hơn hiện tại']+=r[0]>D0[g]
        if 'mien' in pk and pk.get('f5b',99)>pk['mien']:
            loss=dm(ok['f5b'][pk['f5b']][1],g)-dm(ok['mien'][pk['mien']][1],g) if 'f5b' in pk else 0
            L=[l for l in d['r']['f5b'][pk['mien']][2] if any(com(tuple(c))==g for c in l[4])];ro=[l for l in L if l[2]!='lan'];l=ro[0] if ro else None
            key=(l[1],l[2]) if l else ('-','lan từ thành phần khác');why[key]+=loss;whyn[key]+=1
            if l and l[2]=='ngoaile':sup['ít bằng chứng nhất cho ngoại lệ = %d đơn vị'%l[3][1][0] if l[3][1] and l[3][1][0]<6 else '>=6']+=loss
        elif 'mien' in pk and 'f5b' in pk and pk['f5b']<pk['mien']:
            why['f5b SỚM HƠN']-=dm(ok['mien'][pk['mien']][1],g)-dm(ok['f5b'][pk['f5b']][1],g);whyn['f5b SỚM HƠN']+=1
for m in A:print(m,{k:(f'{100*v/TOT:.1f}%' if 'nhóm' not in k and 'không' not in k else v) for k,v in A[m].items()})
print(dict(mono));print('PHẦN MẤT (điểm % hư hại) theo lý do đầu tiên f5b từ chối tại t mà mien nhận:');
for k,v in why.most_common():print('  ',k,f'{100*v/TOT:+.1f}',whyn[k],'nhóm')
print({k:f'{100*v/TOT:.1f}' for k,v in sup.most_common()})
for s in sorted(byS):print(s,byS[s]['hh'],{m:f"{100*byS[s][m,'sớm nhất']/byS[s]['hh']:.0f}" for m in('f5b','mien','mot')},end=' | ')
print()

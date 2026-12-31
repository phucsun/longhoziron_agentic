import json,sys,random,collections
Z=[json.loads(l) for l in open(sys.argv[1])];ck=sys.argv[2] if len(sys.argv)>2 else 'seed'
D=dict(always=lambda z:1,own_replay=lambda z:z['own_ok'],gap=lambda z:z['gap']==0,gap_own=lambda z:z['own_ok'] and z['gap_own']==0,range=lambda z:z['rng']==0,range_own=lambda z:z['own_ok'] and z['rng_own']==0,branch_cov=lambda z:z['cov'],global_id=lambda z:z['glob'],set=lambda z:z['set']['n']==1 and not z['set']['bad'],set_own=lambda z:z['set_own']['n']==1 and not z['set_own']['bad'] and not z['set_own']['badq'])
def ok(z,m):return z[m]['ok'] if m in('set','set_own') else z['ok']
print('ca',len(Z),'điểm đúng',sum(z['ok'] for z in Z))
def st(R,m):
    A=[z for z in R if D[m](z)];return len(A)/len(R),(sum(not ok(z,m) for z in A)/len(A) if A else None)
r=random.Random(0);g=collections.defaultdict(list);src=sorted({(z['n'],z['seed']) for z in Z});tg=sorted({z['v'] for z in Z})
for z in Z:g[(z['n'],z['seed']),z['v']].append(z)
B=[[z for a in r.choices(src,k=len(src)) for b in vb for z in g[a,b]] for vb in (r.choices(tg,k=len(tg)) for _ in range(500))]
for m in D:
    A=[z for z in Z if D[m](z)];e=sum(not ok(z,m) for z in A);S=[st(b,m) for b in B];c=sorted(x[0] for x in S);q=sorted(x[1] for x in S if x[1] is not None)
    # đơn vị độc lập có ≥1 lần nhận
    print(f"{m:11s} nhận {len(A):4d}/{len(Z)} = {100*len(A)/len(Z):5.1f}% [{100*c[12]:.0f};{100*c[487]:.0f}] | sai trong số nhận {e} = {100*e/max(1,len(A)):.1f}% "+(f"[{100*q[int(.025*len(q))]:.1f};{100*q[int(.975*len(q))-1]:.1f}]" if q else '')+f" | nhận đúng/tổng {100*(len(A)-e)/len(Z):.1f}% | nguồn có nhận {len({(z['n'],z['seed']) for z in A})}/{len(src)}")
for m in('set','set_own'):
    Q=[z[m] for z in Z if z[m]['n'] and z[m]['n']>0];print(m,'quá cap',sum(z[m]['n']==-1 for z in Z),'| cấu trúc bị bác',sum(bool(z[m]['bad']) or bool(z[m]['badq']) for z in Z),'| ô chứng nhận',sum(q['cert'] for q in Q),'/',sum(q['K'] for q in Q),'sai',sum(q['wrong'] for q in Q),'| ô mơ hồ',sum(q['amb'] for q in Q),'trong đó nhu cầu sửa đã xác định',sum(q['need_id'] for q in Q),'| tập chứa sự thật',sum(q['chua'] for q in Q),'/',len(Q),'| số trạng thái TB',sum(q['n'] for q in Q)/max(1,len(Q)))
for n in sorted({z['n'] for z in Z}):print(n,{m:'%d/%d sai %d'%(len(A:=[z for z in Z if z['n']==n and D[m](z)]),sum(z['n']==n for z in Z),sum(not ok(z,m) for z in A)) for m in D})

G=collections.defaultdict(list)
for z in Z:G[z['n'],z['seed'],z['v']].append(z)
if max(map(len,G.values()))>1:
    def un(L):
        A=[z['set_own'] for z in L if not z['set_own']['bad'] and not z['set_own']['badq']];return (bool(A) and all(a['n']==1 for a in A) and len({a['h'] for a in A})==1, bool(A) and bool(A[0].get('ok')))
    def ag(L):
        A=[z for z in L if z['own_ok']];return (bool(A) and len({a['h'] for a in A})==1, bool(A) and bool(A[0]['ok']))
    for nm,f in(('union_own',un),('agree_own',ag)):
        R={k:f(L) for k,L in G.items()};A=[v for v in R.values() if v[0]];print(nm,'truy vấn',len(R),'nhận',len(A),'sai',sum(not v[1] for v in A),'| nhận đúng/tổng %.1f%%'%(100*sum(v[1] for v in A)/len(R)),'| sai theo hạt',dict(collections.Counter(k[1] for k,v in R.items() if v[0] and not v[1])))
for m in('own_replay','set_own'):print(m,'sai theo (hạt,k)',dict(collections.Counter(str((z['seed'],z.get('k',z['arm']))) for z in Z if D[m](z) and not ok(z,m))))
rj=[z for z in Z if not z['own_ok']];print('own_replay từ chối',len(rj),'| set_own nhận trong đó',sum(bool(D['set_own'](z)) for z in rj),'đúng',sum(bool(D['set_own'](z)) and z['set_own']['ok'] for z in rj),'| cấu trúc bị bác',sum(bool(z['set_own']['badq'] or z['set_own']['bad']) for z in rj))

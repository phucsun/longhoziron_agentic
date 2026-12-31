import json,sys,collections
for f in sys.argv[1:]:
    R=[json.loads(l) for l in open(f)];N=len(R);print('==',f,N,'ca | đơn vị phân kỳ',f"{100*sum(r['st'][1] for r in R)/max(1,sum(r['st'][0] for r in R)):.1f}%",'| có bên ghi bị bác',sum(bool(r['bac']) for r in R),'| ms p50/p95',sorted(r['ms'] for r in R)[N//2],sorted(r['ms'] for r in R)[int(.95*N)])
    for m in('mot','tap','mien'):
        A=[r for r in R if r[m][0]==1 and r['nc']];e=[r for r in A if not r[m][1]];print(f"  F3-{m:4s} nhận {len(A)} đúng {len(A)-len(e)} sai {len(e)} | đúng/tổng {100*(len(A)-len(e))/N:.1f}% | sai theo hạt {dict(collections.Counter(r['seed'] for r in e))} | chưa giải {sum(r[m][0]==-2 for r in R)} trần {sum(r[m][0]==-1 for r in R)} mơ hồ {sum(r[m][0]>1 for r in R)}")

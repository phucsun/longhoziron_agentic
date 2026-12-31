import json,sys,collections,random
for f in sys.argv[1:]:
    R=[json.loads(l) for l in open(f)];N=len(R);S=sorted({r['seed'] for r in R});print('==',f,N,'ca,',len(S),'cơ chế | có bên ghi bị bác',sum(bool(r['bac']) for r in R),'| ms p50/p95',sorted(r['ms'] for r in R)[N//2],sorted(r['ms'] for r in R)[int(.95*N)])
    g=collections.defaultdict(list)
    for r in R:g[r['seed'],r['v']].append(r)
    V=sorted({r['v'] for r in R});q=random.Random(0);BS=[[x for s in q.choices(S,k=len(S)) for v in vb for x in g[s,v]] for vb in (q.choices(V,k=len(V)) for _ in range(300))]
    for m in('khong','mien','mm','tap','mot'):
        t=lambda L,k:sum(r[m][k] for r in L if r[m]);rc=lambda L:100*t(L,'cancert')/max(1,sum(r['khong']['can'] for r in L));er=lambda L:100*t(L,'suasai')/max(1,t(L,'sua'))
        c=lambda h:(lambda D:f'[{D[7]:.1f};{D[292]:.1f}]')(sorted(map(h,BS)))
        print(f"  {m:6s} ô cần sửa đã chứng nhận đúng {t(R,'cancert')}/{sum(r['khong']['can'] for r in R)} = {rc(R):.1f}% {c(rc)} | sửa sai {t(R,'suasai')}/{t(R,'sua')} = {er(R):.2f}% {c(er)} | ô sai/ô chứng nhận {t(R,'sai')}/{t(R,'cert')} | ca có ô sai {sum(bool(r[m] and r[m]['sai']) for r in R)} | ca chứng nhận trọn {sum(bool(r[m] and r[m]['het']) for r in R)} (sai {sum(bool(r[m] and r[m]['het'] and r[m]['sai']) for r in R)}) | hỏng {sum(not r[m] for r in R)}")

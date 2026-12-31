"""CPU. Ở truy vấn bị gắn cờ (khoảng cách thấp), so: gọi reader đọc MỌI chunk / lấy thêm đoạn BM25 thứ 6..k. Đếm lượt đoạn vàng (mà reader trích được) nằm ngoài top-5 được vớt, và token thêm mỗi truy vấn."""
import sys,io,contextlib;sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): exec(open('miss_signal.py').read())
Z=[]
for x,d in zip(Q,D):
    for (sc,sp,ev),z in zip(x['R'],d[3]):
        g=set().union(*ev)&x['gp']
        if g: O=sorted(range(len(sp)),key=lambda i:-sp[i]);Z.append((sp[O[0]],g,[(x['ps'][i],len(x['ps'][i])/3.98) for i in O],sum(x['ct'])*3.75/3.98,len(x['gp'])-0))
for r,z in zip(X,Z): r['z']=z
tot=sum(len(z[1]-{p for p,_ in z[2][:5]}) for z in Z);print('lượt đoạn vàng ngoài top-5:',tot)
for f in(.1,.25,.5,1):
    F=sorted(X,key=lambda r:r['cach'])[:int(f*len(X))];w=lambda k:sum(len((r['z'][1]-{p for p,_ in r['z'][2][:5]})&{p for p,_ in r['z'][2][5:k]}) for r in F);tk=lambda k:sum(sum(t for _,t in r['z'][2][5:k]) for r in F)/len(F)
    print(f'cờ {100*f:.0f}%: reader vớt',w(10**6),f"({sum(r['z'][3] for r in F)/len(F):.0f} token) |",' | '.join(f'tới top-{k}: {w(k)} ({tk(k):.0f} token)' for k in(10,20,30)))

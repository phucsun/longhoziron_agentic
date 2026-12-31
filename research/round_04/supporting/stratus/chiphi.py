"""Chi phí khấu hao theo số can thiệp K. Đơn giá suy từ số USD CLI báo ở EXEC-12 (bình phương tối thiểu tay, 2 ẩn), không phải bảng giá."""
import json,time,exec8 as X,exec9 as X9,exec11 as Y,exec13 as E
R12=[json.loads(l) for l in open('ep12.jsonl')];U=[(u['usage']['input_tokens']+u['usage']['cache_creation_input_tokens'],u['usage']['cache_read_input_tokens'],u['usage']['output_tokens'],u['usd']) for z in R12 for u in z['do'] if u['usd']]
# giải 3 ẩn bằng phương trình chuẩn
A=[[sum(r[i]*r[j] for r in U) for j in range(3)]+[sum(r[i]*r[3] for r in U)] for i in range(3)]
for i in range(3):
    p=A[i][i];A[i]=[x/p for x in A[i]]
    for k in range(3):
        if k!=i:m=A[k][i];A[k]=[x-m*y for x,y in zip(A[k],A[i])]
a,c,b=[r[3] for r in A];print('đơn giá khớp được, USD/triệu token: vào mới %.2f, vào cache %.2f, ra %.2f | sai số tương đối lớn nhất %.1f%%'%(a*1e6,c*1e6,b*1e6,100*max(abs(a*r[0]+c*r[1]+b*r[2]-r[3])/r[3] for r in U)))
Z=[z|dict(n=60) for z in map(json.loads,open(X.F))]+[json.loads(l) for l in open(X9.F)];av=lambda L:sum(L)/len(L);KS=(1,2,5,10,20,50)
for n in(60,240,480):
    w=X.world(700) if n==60 else X9.world(800,n);z=next(z for z in Z if z['n']==n and z['arm']=='PROG' and z.get('khop'));cd=Y.inst(Y.code(z));ag=[e['id'] for e in w['E'] if e['writer']=='agent'];t=[]
    for m in(1,21):
        t0=time.time();E.srun([dict(code=cd,hist=[],s0=w['s0'],E=w['E'],skip=ag[:1+i%3],own=1) for i in range(m)]);t.append(time.time()-t0)
    ms=(t[1]-t[0])/20*1000
    print(f'\nN={n} | một truy vấn chạy theo tập, gồm cả học lại ràng buộc: {ms:.0f} ms')
    for arm in('DIRECT','DIRECT_H','PROG','PROG_H'):
        L=[z for z in Z if z['n']==n and z['arm']==arm]
        if not L:L=[z for z in R12 if z['ph']=='F' and z['n']==n and z['arm']==arm.replace('_H','') and z['eff']==('high' if '_H' in arm else 'low')]
        if not L:continue
        ti,to=av([z['tin'] for z in L]),av([z['tout'] for z in L]);D='DIRECT' in arm;row=[]
        for K in KS:row.append('%d: %.0fK tok, $%.2f'%(K,((ti+to)*(K if D else 1))/1e3,(a*ti+b*to+(K-1)*(c*ti+b*to)) if D else a*ti+b*to))
        print(f"  {arm:9s} đúng {sum(z['exact'] for z in L)}/{len(L)} vào {ti:.0f} ra {to:.0f} | "+' | '.join(row))

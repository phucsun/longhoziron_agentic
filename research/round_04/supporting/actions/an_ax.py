"""Phân tích AX-1 theo CRITERIA_AX1.md. python3 an_ax.py [FILE]"""
import json,sys,random
from collections import Counter
AR=['A','O','N','R','ON'];M=AR+['C'];ST=['kẹt','xong']
def ci(d,B=4000,seed=0):
    r=random.Random(seed);n=len(d);z=sorted(sum(r.choices(d,k=n))/n*100 for _ in range(B));return 100*sum(d)/n,z[B//40],z[-B//40]
def policy(X,m,seed=0,rep=40):   # nhánh tốt nhất theo tầng, chọn ở nửa kia; so với MỘT nhánh cố định tốt nhất, cũng chọn ở nửa kia
    acc={x['id']:0. for x in X};r=random.Random(seed)
    for _ in range(rep):
        I=X[:];r.shuffle(I);h=len(I)//2
        for tr,te in((I[:h],I[h:]),(I[h:],I[:h])):
            f=lambda S:max(AR,key=lambda a:(sum(x['arm'][a][m] for x in S),-AR.index(a)));b=f(tr);p={s:f([x for x in tr if x['state']==s]) if any(x['state']==s for x in tr) else b for s in ST}
            for x in te:acc[x['id']]+=(x['arm'][p[x['state']]][m]-x['arm'][b][m])/rep
    return list(acc.values())
def an(X,m='strict',say=print):
    o={}
    for nm,S in(('tất cả',X),)+tuple((s,[x for x in X if x['state']==s]) for s in ST):
        if not S:continue
        say(f'\n[{m}] {nm} n={len(S)} | PARSER {100*sum(x["parser"][m] for x in S)/len(S):.1f} | '+' '.join(f'{a} {100*sum(x["arm"][a][m] for x in S)/len(S):.1f}' for a in M))
        for a in M[1:]:
            d=[x['arm'][a][m]-x['arm']['A'][m] for x in S];o[nm,a]=ci(d);say('  %-2s − A: %+.1f [%+.1f;%+.1f] | sửa đúng %d, làm hỏng %d'%(a,*o[nm,a],sum(z>0 for z in d),sum(z<0 for z in d)))
        o[nm,'O-N']=ci([x['arm']['O'][m]-x['arm']['N'][m] for x in S]);say('  O − N: %+.1f [%+.1f;%+.1f]'%o[nm,'O-N'])
    o['policy']=ci(policy(X,m));say('  chọn theo tầng − một nhánh cố định (chéo hai nửa): %+.1f [%+.1f;%+.1f]'%o['policy']);return o
def verdict(o):
    v={};f=lambda k:'CÓ LỢI' if o[k][0]>=3 and o[k][1]>0 else 'KHÔNG ĐÁNG' if o[k][2]<3 else 'CHƯA KẾT LUẬN'
    for a in('O','N','R','ON'):v[a]=f(('tất cả',a))
    p=o['policy'];v['chọn hành động']='PHÁT TRIỂN' if p[0]>=2 and p[1]>0 else 'BỎ, dùng nhánh cố định' if p[2]<2 else 'CHƯA KẾT LUẬN';return v
def main(f):
    X=[json.loads(l) for l in open(f)];assert len({x['id'] for x in X})==len(X)==256,'thiếu hoặc trùng câu';last=[x for x in X if x['t']==x['T']];same=sum(x['arm']['A']['strict']==x['arm']['C']['strict'] for x in last)/len(last);cut=max(sum(x['arm'][a]['why']=='length' for x in X)/256 for a in AR);ok=same>=.95 and cut<=.05
    print('HỢP LỆ' if ok else 'KHÔNG HỢP LỆ',f'| A trùng F ở vòng cuối {same:.1%} | cắt độ dài tối đa {cut:.1%}');print('chi phí TB (vào/ra):',{a:(round(sum(x['arm'][a]['pin'] for x in X)/256),round(sum(x['arm'][a]['pout'] for x in X)/256)) for a in AR})
    Z=[x for x in X if not x['ledger']];print('sổ rỗng (A = O = N theo cấu tạo):',len(Z),{a:sum(x['arm'][a]['strict'] for x in Z) for a in M});o=an(X);an(X,'sub_em');print('\nPHÁN QUYẾT (strict):',verdict(o) if ok else 'không kết luận vì phép thử không hợp lệ')
    with open(f.replace('.jsonl','_blind.md'),'w') as g:   # các cặp lệch để chấm nghĩa, giấu tên nhánh
        r=random.Random(5)
        for x in X:
            P=sorted({x['arm'][a]['pred'] for a in M});
            if len({x['arm'][a]['strict'] for a in M})>1:r.shuffle(P);g.write(f"{x['id']}\n"+''.join(f'  ({i}) {p}\n' for i,p in enumerate(P)))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'ax1.jsonl')

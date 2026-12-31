"""Ít bằng chứng, không lịch sử: 3 chương trình trọn vẹn độc lập (PROG, 3 vòng) trên mỗi vết. Chế độ: ca (cả vết hiện tại), sau (từ lúc agent ghi).
python3 ghep/it_ct.py run | an   (PHÁT TRIỂN, cơ chế đã xem 1300-1311)"""
import sys,os,json,threading,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cham as C,may
from cham import E,M,J,fl,H,X
from goi import X9
from concurrent.futures import ThreadPoolExecutor
XN=os.environ.get('EXEC27')=='xacnhan'      # tập xác nhận: cơ chế và vết mới
CDS=('sau',) if XN else ('ca','sau')
SD=range(1500,1532) if XN else range(1300,1312);VT=(lambda s:12000+s-1500) if XN else (lambda s:10000+s-1300);DUOI='_xn' if XN else '_dev'
F=C.HERE+f'/it_ct{DUOI}.jsonl'
def ca(s,cd):
    v=J(E.nw(M.rules(s)[0],VT(s)))
    if cd=='ca':return v
    k=next(i for i,e in enumerate(v['E']) if e['writer']=='agent');s1=J(v['s0'])
    for e in v['E'][:k]:may.put(s1,e['writes'])
    return dict(v,s0=s1,E=v['E'][k:])
def run():
    X.cl=X9.cl;D={(z['seed'],z['cd'],z['k']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock()
    def one(q):
        if q in D:return
        s,cd,k=q
        for _ in range(2):
            try:st,l=X.prog(ca(s,cd),3);break
            except Exception as e:print('LỖI',q,repr(e)[:150],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(dict(seed=s,cd=cd,k=k,r=st)|l)+'\n')
    with ThreadPoolExecutor(8) as e:list(e.map(one,[(s,cd,k) for k in range(3) for cd in reversed(CDS) for s in SD]))
def an():
    Z=collections.defaultdict(dict)
    for z in map(json.loads,open(F)):Z[z['cd'],z['seed']][z['k']]=z
    for cd in CDS:
        n=im=kh=can=con=0;t=collections.Counter();vo=0;bd_=nt=pha=0
        for (c,s),q in sorted(Z.items()):
            if c!=cd or len(q)<3:continue
            v=J(E.nw(M.rules(s)[0],VT(s)));cur,rt=fl(v['st']),fl(v['rt']);R=[fl(q[k]['r']) for k in range(3)];e=[H(r,rt) for r in R]
            for k in range(3):n+=1;kh+=q[k]['khop'];im+=q[k]['khop'] and e[k]>0;can+=H(cur,rt);con+=e[k]
            bd=len({json.dumps(q[k]['r'],sort_keys=True) for k in range(3)})>1;t[('bất đồng' if bd else 'cùng đáp án')+(', có bản sai' if any(e) else ', đều đúng')]+=1
            K=set().union(*R,cur,rt);g=lambda d,k:d.get(k,'∅')
            o={k:g(R[0],k) if len({g(r,k) for r in R})==1 else g(cur,k) for k in K};nt+=sum(o[k]!=g(rt,k) for k in K);pha+=sum(g(cur,k)==g(rt,k)!=o[k] for k in K);bd_+=H(cur,rt)
        print({'ca':'cả vết hiện tại','sau':'chỉ sau khi agent ghi'}[cd],'| chương trình',n,'khớp nhật ký',kh,'| khớp mà sai (im lặng)',im,'| gỡ TB',f'{100*(1-con/can):.1f}%','| theo ca:',dict(t),'| chỉ sửa ô cả 3 đồng ý: gỡ',f'{100*(1-nt/bd_):.1f}% phá {pha}')
if __name__=='__main__':globals()[sys.argv[1]]()

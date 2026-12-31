"""Bất định thật theo lượng bằng chứng (ORACLE đúng họ luật; không gọi model). 'Một nghiệm' = rút 1 cơ chế từ tập khớp (điểm ước lượng lý tưởng).
python3 ghep/itbangchung.py N"""
import sys,os,json,collections,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import thu_may as T,cham as C
from thu_may import may,M,E
from concurrent.futures import ProcessPoolExecutor
J=C.J;fl=C.fl;H=C.H
def one(a):
    s,j,V0=a;P=M.rules(s)[0];v=J(E.nw(P,V0+j));h=J(E.nw(P,s));cur,rt=fl(v['st']),fl(v['rt']);o=[]
    # bằng chứng: nửa sau của vết hiện tại; cả vết hiện tại; thêm lịch sử
    k=next(i for i,e in enumerate(v['E']) if e['writer']=='agent');s1=json.loads(json.dumps(v['s0']))
    for e in v['E'][:k]:may.put(s1,e['writes'])
    for nm,L in(('chỉ sau khi agent ghi',[[s1,v['E'][k:]]]),('cả vết hiện tại',[[v['s0'],v['E']]]),('thêm một lịch sử',[[h['s0'],h['E']],[v['s0'],v['E']]])):
        r=may.chay(dict(code=T.CODE,logs=L,s0=v['s0'],E=v['E'],skip=[e['id'] for e in v['E'] if e['writer']=='agent']))
        if 'R' not in r:o.append((nm,None));continue
        R=[(fl(x),p) for x,p in r['R']];Lu=C.luat(R,cur);can=H(cur,rt);o.append((nm,dict(n=len(R),can=can,diem=sum(p*(H(x,rt)>0) for x,p in R),diem_o=sum(p*H(x,rt) for x,p in R),mbr=H(Lu['MBR'],rt),nt=H(Lu['nhat_tri'],rt),ntpha=sum(cur.get(q)==rt.get(q)!=Lu['nhat_tri'].get(q) for q in set(cur)|set(rt)))))
    return s,o
if __name__=='__main__':
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:R=list(ex.map(one,[(s,j,V0) for V0,b in((8000,1100),(10000,1300),(11000,1400)) for s in range(b,b+12) for j in range(0,20,2)]))
    D=collections.defaultdict(list);tr=collections.Counter()
    for s,o in R:
        for n,z in o:
            if z:D[n].append(z)
            else:tr[n]+=1
    for n,L in D.items():
        c=sum(z['can'] for z in L);print(f"{n:24s} ca {len(L)} (tràn {tr[n]}) | còn >1 đáp án {100*sum(z['n']>1 for z in L)/len(L):.0f}% | một nghiệm: sai ở {100*sum(z['diem'] for z in L)/len(L):.0f}% ca, gỡ {100*(1-sum(z['diem_o'] for z in L)/c):.1f}% | MBR gỡ {100*(1-sum(z['mbr'] for z in L)/c):.1f}% | nhất trí gỡ {100*(1-sum(z['nt'] for z in L)/c):.1f}%, phá {sum(z['ntpha'] for z in L)}")

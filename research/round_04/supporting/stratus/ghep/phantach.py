"""Lỗi im lặng do thiếu bằng chứng hay do giả thuyết? ORACLE đúng họ luật; kiểm độc lập kết quả của Codex 98. python3 ghep/phantach.py"""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,thu_may as T,cham as C
from concurrent.futures import ProcessPoolExecutor
fl=C.fl
def one(q):
    s,cd=q;w=C.J(I.ca(s,cd));V,info=T.may.suy(g:={**(lambda d:(exec(T.CODE,d),d)[1])({})},[[w['s0'],w['E']]])
    try:R=T.may.the_gioi(g,V,w['s0'],w['E'],{e['id'] for e in w['E'] if e['writer']=='agent'},cap=6000,gio=100)
    except T.may.Tran:return s,cd,None
    return s,cd,[fl(x) for x,_ in R]
if __name__=='__main__':
    Z=[json.loads(l) for l in open(I.F)]
    with ProcessPoolExecutor(8) as ex:O={(s,c):R for s,c,R in ex.map(one,[(s,c) for s in range(1300,1312) for c in('ca','sau')])}
    for cd in('ca','sau'):
        t=collections.Counter();ct=[]
        for z in Z:
            if z['cd']!=cd or not z['khop']:continue
            R=O[z['seed'],cd]
            if R is None:t['tràn']+=1;continue
            rt=fl(C.J(I.ca(z['seed'],cd)['rt']));r=fl(z['r']);a=b=0;assert any(C.H(x,rt)==0 for x in R)
            for k in set(rt)|set(r):
                if r.get(k,'∅')!=rt.get(k,'∅'):
                    if r.get(k,'∅') in {x.get(k,'∅') for x in R}:b+=1
                    else:a+=1
            t['ô sai bị oracle loại']+=a;t['ô sai vẫn khả thi']+=b;t['bản sai']+=a+b>0;t['bản sai có ô bị loại']+=a>0
        print(cd,dict(t),'| số đáp án khả dĩ theo cơ chế',{s:O[s,cd] and len(O[s,cd]) for s in range(1300,1312)})

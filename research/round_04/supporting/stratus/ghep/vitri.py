"""Phân rã thất bại của đối thủ, chế độ 'sau', tập phát triển. Không gọi model. Mỗi ô h0 sai: ba biến thể có đích có nghi không, và có cho giá trị đúng không."""
import sys,os,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,cham as C,doi,chamdoi as K
fl,H,J,g=C.fl,C.H,C.J,K.g;t=collections.Counter();pc=collections.defaultdict(list);tk=collections.Counter()
for s in I.SD:
    w=I.ca(s,'sau');rt=fl(J(w['rt']));h=fl(doi.Z0[s,'sau',0]['r']);z=K.Z['sau',s];R={n:[fl(p['r']) for p in z[n]['ps'] if p['khop'] and p['r']] for n in('TGT','TGT0','TGTQ','DIV','IND3')}
    R['IND']=R.pop('IND3')+[fl(doi.Z0[s,'sau',k]['r']) for k in(1,2) if doi.Z0[s,'sau',k]['khop']]
    for n in('TGT','TGT0','TGTQ','DIV','IND3'):tk[n,'vào']+=z[n]['tin'];tk[n,'ra']+=z[n]['tout']
    for k in range(3):tk['PROG','vào']+=doi.Z0[s,'sau',k]['tin'];tk['PROG','ra']+=doi.Z0[s,'sau',k]['tout']
    E=[k for k in set(h)|set(rt) if g(h,k)!=g(rt,k)]
    if not E:continue
    q={n:[sum(any(g(r,k)!=g(h,k) for r in x) for k in E),sum(any(g(r,k)==g(rt,k) for r in x) for k in E)] for n,x in R.items()};pc[s]=(len(E),q)
    U=[r for n in('TGT','TGT0','TGTQ') for r in R[n]];A=U+R['DIV']+R['IND']
    for k in E:
        t['ô sai']+=1;nn=sum(any(g(r,k)!=g(h,k) for r in R[n]) for n in('TGT','TGT0','TGTQ'));t[f'nghi bởi {nn}/3 biến thể có đích']+=1;t['có giá trị đúng ở gộp 9 đối thủ']+=any(g(r,k)==g(rt,k) for r in U);t['có giá trị đúng ở gộp mọi bản']+=any(g(r,k)==g(rt,k) for r in A)
print(dict(t));print('cơ chế: ô sai {biến thể:[nghi, có giá trị đúng]}')
for s,(e,q) in pc.items():print(s,e,q)
print('token',dict(tk))

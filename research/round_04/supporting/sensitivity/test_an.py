import sys,os,io,contextlib;sys.argv=['x'];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import sens as m
def fill(f):
    m.C.clear()
    for i in m.pick():
        K=m.KS(i)
        for r in m.E[i]['A']['rounds']:
            for j,t in enumerate(r['raw']):
                for c in m.CFG:
                    (T,pp),_=m.CFG[c]
                    for s in m.SEEDS[c]: m.C[m.hashlib.sha256(f'{T}|{pp}|{s}|512|{m.sub_prompt(K[j],r["q"])}'.encode()).hexdigest()]=[f(c,s,t)]
    b=io.StringIO()
    with contextlib.redirect_stdout(b): m.an()
    return b.getvalue()
same=fill(lambda c,s,t:t);assert 'S1 phủ c2−c0 +0.0 [+0.0;+0.0]' in same and 'S2 đọc lặp 3 seed (c2 gộp − c2 một lượt) +0.0' in same
o=fill(lambda c,s,t:'Unknown' if c=='c2' and s==1 else t);print(o);c0=[l for l in o.split('\n') if l.startswith('c0')][0];c2=[l for l in o.split('\n') if l.startswith('c2')][0]
f=lambda l,k:float(l.split(k)[1].split()[0].strip('%|)'));assert abs(f(c2,'phủ vàng')-f(c0,'phủ vàng')*2/3)<.11 and f(c2,'gộp mọi seed')==f(c0,'gộp mọi seed')
q=fill(lambda c,s,t:t[:-1]+' unknown' if c=='c2' and 'nknown' not in t else t);l=[l for l in q.split('\n') if l.startswith('c2')][0];assert f(l,'gốc')==0,'có Unknown thì sau lọc gốc phải bằng 0';print('ĐẠT')

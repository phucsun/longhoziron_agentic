import sys,os,io,contextlib;sys.argv=['x'];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import p9 as m
I=m.items();assert len(I)==len({x['id'] for x in I});print(len(I),'câu, cặp khuôn',sorted({x['tpl'] for x in I}))
for x in I:
    assert sum(x['needle'] in p for p in x['P'])==1 and x['needle'] in x['P'][x['j']] and x['needle'] in m.chunk(x,x['j']//m.CP) and not any(x['needle'] in m.chunk(x,c) for c in x['rnd'])
    assert len(x['P'][x['j']].split())==100,'đoạn vàng không được lộ theo độ dài';assert m.rank(x['needle'],x['P'],x['j'])==1 and m.rank('zzzz',x['P'],x['j'])==len(x['P'])
def run(exp,rd):
    X=[]
    for x in I:
        def f(p,mx,x=x):
            if mx==300: return [x['needle'] if exp else 'zzz']
            return ['Unknown' if x['needle'] not in p or rd=='câm' else '{"evidence":"'+x['needle']+'","answer":"'+(x['ch'] if rd=='đúng' else 'Bob')+'"}']
        m.gen=f;X.append(m.one(x))
    b=io.StringIO()
    with contextlib.redirect_stdout(b): m.an(X)
    a=lambda k:round(100*sum(x[k] for x in X)/len(X));return a('tra'),a('doc'),a('doc_trich'),a('nhieu'),b.getvalue()
t=run(True,'đúng');print(t);assert t[0]>=95 and t[1:4]==(100,100,0)
t=run(False,'đúng');assert t[0]<=5 and t[1]==100
t=run(True,'câm');assert t[:3]==(0,0,0)
t=run(True,'sai');assert t[:3]==(0,0,100),'trả lời sai không được tính đúng'
def dau(X):
    b=io.StringIO()
    with contextlib.redirect_stdout(b): m.an(X)
    return b.getvalue().split('từng cặp khuôn ')[1].split('\n')[0]
Z=lambda i,tr,d:dict(id=i,tpl=str(i%5),hop='a',r0=9,r1=9,r2=9,r3=9,doc=d,doc_trich=d,tra=tr,nhieu=0)
assert dau([Z(i,0,1) for i in range(10)])=='{-1}' and dau([Z(i,1,1) for i in range(10)])=='{1}' and dau([Z(i,0,0) for i in range(10)])=='KHÔNG','hiệu bằng 0 không được coi là ổn định'
print('ĐẠT')

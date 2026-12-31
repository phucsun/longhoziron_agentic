import json,os,random,tempfile,contextlib,io,ax1 as X,an_ax as N
O,E,CT=X.load();from_=[X.state(o) for o in O if o['R']];print('trạng thái',{s:sum(a[1]==s for a in from_) for s in('kẹt','xong')},'bỏ vì không có vòng',sum(not o['R'] for o in O))
c=[]
for o in O:
    if not o['R']:continue
    t,s,L,new,a=X.build(o,E[o['id']],CT[o['id']]);assert not set(L)&set(new);assert a['A'][0]==a['R'][0] and a['O'][0].endswith(a['A'][0]) and a['N'][0].count('[New passage]')==len(L)==a['O'][0].count('[Source passage]')
    if t==len(o['R']):assert a['A'][0]==X.fnd(E[o['id']]['A']['rounds'])
    c.append([len(a[k][0])/3.75 for k in('A','O','N','ON')])
print('token bằng chứng TB A/O/N/ON',[round(sum(z)/len(c)) for z in zip(*c)],'tối đa',round(max(map(max,c))))
with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()):
    f=d+'/a.jsonl';k=[0]
    def llm(p,mx):k[0]+=1;return ['<answer>Paris</answer>',9,9,'stop']
    X.main(0,5,llm,f);X.main(0,5,llm,f);assert k[0]==25 and len(open(f).readlines())==5
def syn(pr,n=256,seed=0):
    r=random.Random(seed);Z=[]
    for i in range(n):
        s='kẹt' if i<119 else 'xong';u=r.random();Z.append(dict(id=i,state=s,arm={a:dict(strict=int(u<pr.get((s,a),.7))) for a in N.M},parser=dict(strict=0)))
    return Z
q=lambda *a,**k:None
v=N.verdict(N.an(syn({}),say=q));assert v['O']=='KHÔNG ĐÁNG' and v['chọn hành động'].startswith('BỎ'),v
v=N.verdict(N.an(syn({('kẹt','O'):.85,('xong','O'):.8}),say=q));assert v['O']=='CÓ LỢI' and v['chọn hành động'].startswith('BỎ'),v
v=N.verdict(N.an(syn({('kẹt','O'):.95,('xong','O'):.5,('xong','N'):.95,('kẹt','N'):.5}),say=q));assert v['chọn hành động']=='PHÁT TRIỂN',v
print('ĐẠT')

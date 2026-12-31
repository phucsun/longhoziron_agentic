import json,sys,re;sys.path[:0]=['.','gap','../actions','../verify'];sys.argv=['x','claude','0'];import jr1 as X,gap_oracle as O
from concurrent.futures import ThreadPoolExecutor
D={r['id']:r for r in X.U.D};M=dict(tin=0,tout=0,calls=0)
RN={(1,2):(('Titian','Verrani'),('Venice','Casmora')),(2,2):(('Rapson','Harkell'),('Minneapolis','Tarrowby')),(4,2):(('Serena Ryder','Selma Oakhurst'),('Toronto','Calverport')),(4,3):(('Toronto','Calverport'),('Casa Loma','Casa Verdine')),(5,2):(('Appleton','Pellworth'),('Outagamie','Wendassic')),(5,3):(('Outagamie','Wendassic'),('Brown County','Marlin County')),(5,4):(('Brown County','Marlin County'),('Green Bay','Stone Harbor')),(11,2):(('Aragon','Velmora'),('Barcelona','Calvira'),('Martin','Berengar')),(12,2):(('Gabrieli','Alvanesi'),('Venice','Casmora')),(13,2):(('California','Oremia'),('Brannan','Tolliver')),(13,3):(('Brannan','Tolliver'),('Sacramento','Merrow Falls')),(13,4):(('Sacramento','Merrow Falls'),('Rio Linda','Alta Rosa')),(16,2):(('Merkel','Hallström'),('East German','West Norland'),('Germany','Norland'))}
def f(it):
    (n,h),mp=it;c=O.C[n-1];r=D[c['id']];ix=X.L.IX(r['context']);N=len(ix.P);ln=[len(p) for p in ix.P];tot=sum(ln);acc=0;ch={}
    for j in range(N):ch.setdefault(min(3,int(4*acc/tot)),[]).append(j);acc+=ln[j]
    num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];d=num.index(int(r['hops'][h-1]['doc']));I=next(I for I in ch.values() if d in I);s=re.sub(r'#(\d+)',lambda m:c['gold'][int(m[1])-1],c['plan'][h-1])
    def sub(t):
        for a,b in mp:t=t.replace(a,b)
        return t
    A="Answer from the text with the shortest possible answer. If the text does not state it directly, give the answer it best supports. Write NONE only if the text gives no basis for any answer.\nAnswer:";g=sub(c['gold'][h-1]);o=[]
    q0=X.f(f"Question: {s}\n\nAnswer from memory with the shortest possible answer. Write NONE only if you have no idea.\nAnswer:",M).split('\n')[0]
    P=[sub(ix.P[j]) for j in I];q1=X.f("Text:\n"+'\n\n'.join(P)+f"\n\nQuestion: {sub(s)}\n\n{A}",M).split('\n')[0]
    key=mp[0][1];Q=[p for p in P if key not in p];q2=X.f("Text:\n"+'\n\n'.join(Q)+f"\n\nQuestion: {sub(s)}\n\n{A}",M).split('\n')[0]
    ok=lambda a,g:X.U.same(re.sub(r'\([^)]*\)?','',a.replace('*','')).split('.')[0],g) or g.split()[0].lower() in a.lower()
    return n,h,sub(s)[:60],g,ok(q0,c['gold'][h-1]),q0[:45],ok(q1,g),q1[:60],q2[:60],bool(re.match(r'\W*none',q2,re.I)),len(P)-len(Q)
with ThreadPoolExecutor(4) as e:R=list(e.map(f,RN.items()))
json.dump(R,open('gap/bindctl.json','w'),ensure_ascii=False,indent=1)
for r in R:print(*r,sep=' | ')
print('n',len(R),'trí nhớ',sum(r[4] for r in R),'REN',sum(r[6] for r in R),'REN− trả NONE',sum(r[9] for r in R),M)

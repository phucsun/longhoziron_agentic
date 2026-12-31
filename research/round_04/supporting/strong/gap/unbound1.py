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
    P=[sub(ix.P[j]) for j in I];p=re.sub(r'#\d+','[any]',c['plan'][h-1]);u=sub(re.sub(r'#(\d+)',lambda m:c['gold'][int(m[1])-1],'#%d'%(h-1)));z=[];U=X.U.same
    for t in("For every entity that can fill the blank, list what the text states or suggests, even if the evidence is indirect. One per line: entity | answer | stated or suggested. Write NONE if there is none.","Go through every entity in the text for which this question makes sense, one by one. For each one, give the answer the text best supports, even if the evidence is indirect. Skip an entity only if the text gives no basis at all. One per line: entity | answer | stated or suggested."):
        a=X.f("Text:\n"+'\n\n'.join(P)+f"\n\nQuestion, where [any] is a blank that stands for any entity:\n{p}\n\n{t}",M);R=[[x.strip(' *`') for x in l.strip().strip('|').split('|')] for l in a.splitlines()];R=[r for r in R if len(r)==3];hit=[r for r in R if (U(r[0],u) or mp[0][1].split()[-1].lower() in r[0].lower()) and (U(r[1],g) or g.split()[0].lower() in r[1].lower())];z+=[len(R),bool(hit),hit[:1]]
    return (n,h,p[:50],u,g,*z)
with ThreadPoolExecutor(4) as e:R=list(e.map(f,RN.items()))
json.dump(R,open('gap/unbound1.json','w'),ensure_ascii=False,indent=1)
for r in R:print(*r,sep=' | ')
print('n',len(R),'U1 trúng',sum(r[6] for r in R),'dòng TB',sum(r[5] for r in R)/13,'| U1F trúng',sum(r[9] for r in R),'dòng TB',sum(r[8] for r in R)/13,M)

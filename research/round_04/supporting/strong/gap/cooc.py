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
    P=[sub(ix.P[j]) for j in I];o=[]
    for rel in("place of birth","place of death","place of burial","city where they went to university"):
        z=X.f("Text:\n"+'\n\n'.join(P)+f"\n\nQuestion: {rel} of {NM[n]}\n\n{A}",M).split('\n')[0];o.append((rel,g.split()[0].lower() in z.lower(),bool(re.match(r'\W*none',z,re.I)),z[:60]))
    return n,NM[n],s[:16],g,o
NM={1:'Verrani',2:'Ralph Harkell',4:'Selma Oakhurst',12:'Giovanni Alvanesi',13:'Samuel Tolliver'}
with ThreadPoolExecutor(5) as e:R=list(e.map(f,[(k,v) for k,v in RN.items() if k in((1,2),(2,2),(4,2),(12,2),(13,3))]))
json.dump(R,open('gap/cooc.json','w'),ensure_ascii=False,indent=1)
for r in R:print(*r[:4],sep=' | ');[print('     ',*x) for x in r[4]]
L=[x for r in R for x in r[4] if not r[2].startswith(x[0])];print('quan hệ không có nhãn',len(L),'| trả cùng địa danh',sum(x[1] for x in L),'| NONE',sum(x[2] for x in L))

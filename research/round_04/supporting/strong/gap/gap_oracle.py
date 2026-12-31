"""Can thiệp từng thành phần trên bảng đóng băng, không gọi model. Chú giải tay của Claude."""
import json,sys,re;sys.path[:0]=['gap'];from join2 import *
C=json.load(open('gap/cases.json'))
E={1:'SIS',2:'SISS',3:'SAA',4:'SII',5:'SIII',6:'SAS',7:'AASS',8:'ASS',9:'SAA',10:'SSA',11:'AIA',12:'SIA',13:'SWII',14:'SSS',15:'ASS',16:'SIA'}
AL={7:[('NFL (American football) team, implied because they drafted Goldberg in the 1990 NFL draft','NFL'),('professional American football team (NFL)','NFL'),('American football team (National Football League team)','NFL'),('NFL (professional football) team','NFL')],9:[('Hind','Hindu')],13:[('United States','usa')],15:[('Jucy Lucy','juicy lucy')]}
RN={3:[(2,"St. Peter's Basilica",'Saint Peter',None),(3,'Governor of Vatican City','Vatican City',None)],6:[(2,"St. Peter's Basilica",'Saint Peter',None)],8:[(1,'Religion in Jordan','religion',None)],9:[(2,'Partition of India','Pakistan',None),(2,'Dominion of India','Pakistan',None)],10:[(3,'Lexus RX 350','Lexus',None)],11:[(1,'Piedratajada','Piedratajada','Aragon'),(3,'Palau de la Generalitat in Barcelona','Barcelona',None)],12:[(3,'Bridge of Sighs','Venice','over the Rio di Palazzo')],16:[(3,"Women's football in East Germany",'East Germany',None)]}
def ok(a,c):
    a=canon(a);return any(a==canon(g) or (len(canon(g).split())>1 and a.startswith(canon(g)+' ')) or (canon(g) and f' {canon(g)} ' in f' {a} ' and len(a.split())<=len(canon(g).split())+12  # nới có chủ ý: ô thô còn kèm lời giải thích; đã đọc tay ca 7 và 14
        ) or (len(a)>3 and f' {a} ' in f' {canon(g)} ') for g in c['answers'])
def rows(c,er=0,rn=0,ex=0):
    T=[tuple(t) for t in c['table']];k=len(c['plan'])
    if rn:T=[next(((h,u2,v2 or v,z) for hh,u1,u2,v2 in RN.get(c['n'],[]) if hh==h and canon(u1)==canon(u)),(h,u,v,z)) for h,u,v,z in T]
    if ex:
        for i in range(1,k+1):
            if E[c['n']][i-1] in 'IMW':T.append((i,c['gold'][i-2],c['gold'][i-1],-1))
    return T
def run(er,rn,ex,only=None):
    u=h=amb=0;cuts=[];per={};sp=0;path=0
    for c in C:
        P=[dict(refs=[int(x) for x in re.findall(r'#(\d+)',p)],text=p) for p in c['plan']];r=join(P,rows(c,er,rn,ex),AL.get(c['n'],[]) if er else []);A=r['answers'];g=[a for a in A if ok(a,c)];bad_=[a for a in A if not ok(a,c)]
        s='đúng' if g and not bad_ else 'mơ hồ' if g else 'sai' if A else f"đứt@{r['cut']}";per[c['n']]=s;u+=s=='đúng';h+=bool(g);amb+=s=='mơ hồ';sp+=s=='sai'
    return u,h,amb,sp,per
if __name__=='__main__':
    json.dump({c['n']:dict(edges=list(E[c['n']]),alias=AL.get(c['n'],[]),rel=RN.get(c['n'],[])) for c in C},open('gap/annot.json','w'),ensure_ascii=False,indent=1)
    for nm,a in [('gốc',(0,0,0)),('+thực thể',(1,0,0)),('+quan hệ',(0,1,0)),('+thực thể+quan hệ',(1,1,0)),('+cạnh thiếu',(0,0,1)),('+cạnh thiếu+thực thể',(1,0,1)),('+cạnh thiếu+quan hệ',(0,1,1)),('cả ba',(1,1,1))]:
        u,h,m,s,p=run(*a);print(f'{nm:24} duy nhất đúng {u:2} | chứa đúng {h:2} | mơ hồ {m} | sai {s} |',p)
    A=''.join(E.values());print('cạnh',len(A),{x:A.count(x) for x in 'SAIMW'},'| câu mọi cạnh có trong bảng',sum(not set(e)&set('IMW') for e in E.values()))

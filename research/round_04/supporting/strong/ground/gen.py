import random,json
CON=['base','entity_sub','alias','homonym','negation','temporal','missing','rel_sub','mention','conflict'];SUF=CON[:6];INS=CON[6:9]
def names(r,n,suf=('',)):
    A=['Bar','Cel','Dor','Fen','Gar','Hol','Jor','Kel','Lum','Mar','Nev','Ost','Pel','Quin','Ros','Sel','Tar','Ulm','Ver','Wes','Yar','Zel'];B=['a','e','i','o','u'];C=['bin','dric','fast','gan','lock','mond','nor','rick','sell','ton','vane','wick','dell','mar','thorpe'];S=set()
    while len(S)<n:S.add(r.choice(A)+r.choice(B)+r.choice(C)+r.choice(suf))
    return r.sample(sorted(S),n)
def world(w,m=8,pad=0):
    r=random.Random(1000+w);nm=names(r,m*7+8);P=[f'{a} {b}' for a,b in zip(nm[:m],nm[m:2*m])];T=nm[2*m:3*m];R=nm[3*m:4*m];W=['The '+x+' Letters' for x in nm[4*m:5*m]];T2=nm[5*m:6*m];x=nm[7*m:]
    perm=lambda:(lambda q:q)(r.sample(range(m),m))
    a,d,v=perm(),perm(),perm();occ=['botanist','sailor','printer','judge','surveyor','clockmaker','painter','engineer'];t=r.randrange(m);p=P[a[t]];town=T[d[a[t]]];riv=R[v[d[a[t]]]];o=(t+1)%m;town2=T[d[a[o]]];riv2=R[v[d[a[o]]]];oc,oc2=r.sample(occ,2)
    born=perm();lec=perm();S={}
    for i in range(m):
        S['A',i]=f'{W[i]} was written by {P[a[i]]}.';S['D',a[i]]=f'{P[a[i]]} died in {T[d[a[i]]]}.';S['V',d[a[i]]]=f'{T[d[a[i]]]} lies on the river {R[v[d[a[i]]]]}.'
        S['B',i]=f'{P[i]} was born in {T2[born[i]]}.';S['L',i]=f'{P[i]} once lectured in {T[lec[i]] if T[lec[i]]!=T[d[i]] else T2[lec[i]]}.';S['U',i]=f'{T2[i]} lies on the river {x[0] if i%2 else x[1]}.'
    k=('D',a[t]);seed=r.random();O={}
    for c in CON:
        Q=dict(S);g=[riv];al=x[2]+' '+x[3]
        if c=='entity_sub':Q[k]=f'{p} died in {town2}.';g=[riv2]
        if c=='alias':Q[k]=f'{al} died in {town}.';Q['X',0]=f'{p} was also known as {al}.'
        if c=='homonym':Q['A',t]=f'{W[t]} was written by the {oc} {p}.';Q[k]=f'The {oc} {p} died in {town}.';Q['X',0]=f'The {oc2} {p} died in {town2}.'
        if c=='negation':Q['X',0]=f'{p} did not die in {town2}, although an early notice said so.'
        if c=='temporal':Q['V',d[a[t]]]=f'{town} now lies on the river {riv}.';Q['X',0]=f'Until the canal was cut, {town} lay on the river {riv2}.'
        if c=='missing':del Q[k];g=[]
        if c=='rel_sub':Q[k]=f'{p} owned a house in {town}.';g=[]
        if c=='mention':del Q[k];Q['X',0]=f'A portrait of {p} hangs in the town hall of {town}.';g=[]
        if c=='conflict':Q['X',0]=f'{p} died in {town2}, according to the parish register.';g=[riv,riv2]
        L=[Q[z] for z in sorted(Q,key=str)];q=random.Random(str((w,'thứ tự')));key={s:q.random() for s in sorted(set(S.values())|set(L))};L.sort(key=lambda s:key[s])
        O[c]=dict(id=f'{w}-{c}',cond=c,w=w,sents=L,gold=g,rivers=sorted(set(R)|{x[0],x[1]}),lure=riv,q=f'On which river does the town where the author of {W[t]} died lie?',plan=[f'author of {W[t]}','town where #1 died','river on which #2 lies (now)'])
    return list(O.values())
if __name__=='__main__':
    D=[y for w in range(8) for y in world(w)];json.dump(D,open('ground/data.json','w'),ensure_ascii=False,indent=1);print(len(D),len(D[0]['sents']));[print(y['cond'],y['gold'],y['q']) for y in D[:10]];print(*D[2]['sents'][:12],sep='\n')
    # kiểm: dữ kiện vàng, tên không đè nhau
    for y in D:assert all(sum(g in s for s in y['sents'])>=1 for g in y['gold']) and len(set(y['rivers']))==len(y['rivers'])

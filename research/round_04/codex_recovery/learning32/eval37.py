from evaluate import *
X,g=prepare()
R=json.load(open('info37/folds.json'))
for cell in 'ABCDEF':
    rows=[(i,p) for k,i,l,p in R if k==cell]
    print(cell,len(rows),'correct/harm/abstain',end=' ')
    for m in rows[0][1]:
        print(m,*[sum(x)/len(rows)*60 for x in zip(*[(p[m]==target(i),p[m]!=None and p[m]!=target(i)==X[i][-1][1],p[m]==None) for i,p in rows])],end=' ')
    print()

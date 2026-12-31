from collections import Counter
r=lambda f:{(p:=l.strip().split('|'))[1]:p for l in open(f) if l.count('|')>=4}
A,B=r('labels_claude.txt'),r('labels_codex.txt');I=[i for i in A if i in B];print(len(I),'ca chung')
for c,n in((2,'S'),(3,'L')):
    po=sum(A[i][c]==B[i][c] for i in I)/len(I);ca,cb=Counter(A[i][c] for i in I),Counter(B[i][c] for i in I);pe=sum(ca[k]*cb[k] for k in ca)/len(I)**2
    print(n,f'trùng {po:.0%} kappa {(po-pe)/(1-pe):.2f}',dict(ca),dict(cb))
for i in I:
    if A[i][2:4]!=B[i][2:4]:print(i,'| C',A[i][2:],'| X',B[i][2:])

# Các nhánh nén memory cho MuSiQue. Fact có kiểu: (bước, đầu, đuôi). Chuỗi p = (i, [nút0, nút1, ...]) gồm các bước i, i+1, ...; nút None = đã bỏ khi ghép.
import json,re
from ext2 import nz,sim
BAD=re.compile(r'\bnot\b|none|unknown|no information|does not|unspecified|paragraph',re.I)
def clean(E): return [e for e in E if not BAD.search(e[2]) and not BAD.search(e[1])]
def key(s): return ' '.join(nz(s))
def seg(p):                       # hiển thị: Q2>Q3: A > B > C, nút đã bỏ không tốn tên
    i,n=p; k=len(n)-1; return f"{i}{'-%d'%(i+k-1) if k>1 else ''}:"+'>'.join(x for x in n if x is not None)
def size(M): return sum(len(seg(p)) for p in M)+max(0,len(M)-1)
def join(M):                      # nối không mất thông tin mọi cặp khớp đầu-đuôi một-một
    M=list(M);ch=True
    while ch:
        ch=False
        for a in M:
            nx=[b for b in M if b is not a and b[0]==a[0]+len(a[1])-1 and b[1][0] is not None and a[1][-1] is not None and sim(a[1][-1],b[1][0])]
            if len(nx)!=1: continue
            b=nx[0]; pv=[c for c in M if c is not b and b[0]==c[0]+len(c[1])-1 and sim(c[1][-1],b[1][0])]
            if len(pv)!=1: continue
            k=min(M.index(a),M.index(b)); M=[c for c in M if c is not a and c is not b]; M.insert(k,(a[0],a[1]+b[1][1:]));ch=True;break
    return M
def add(M,E):
    seen={(p[0],tuple(map(key,p[1]))) for p in M if len(p[1])==2}
    for s,h,t in E:
        p=(s,['Q' if s==1 else h,t])
        if (s,tuple(map(key,p[1]))) not in seen and not any(c[0]<=s<c[0]+len(c[1])-1 and all(x is not None and key(x)==key(y) for x,y in zip(c[1][s-c[0]:s-c[0]+2],p[1])) for c in M): M=M+[p];seen.add((s,tuple(map(key,p[1]))))
    return join(M)
def fit(M,B,con,pol):
    M=list(M)
    while size(M)>B:
        if con:
            c=next((p for p in M if any(x is not None for x in p[1][1:-1])),None)
            if c: M[M.index(c)]=(c[0],[c[1][0]]+[None]*(len(c[1])-2)+[c[1][-1]]);continue
        free=[p for p in M if p[0]!=1] or M      # chuỗi đã neo vào câu hỏi (bước 1) xoá sau cùng
        w=max(free,key=lambda p:len(seg(p))) if pol=='long' else min(free,key=lambda p:len(p[1])) if pol=='short' else free[0]
        M.remove(w)
    return M
def run(X,B,con,pol):
    M=[]
    for E in X: M=fit(add(M,E),B,con,pol)
    return M
def full(X):
    M=[]
    for E in X: M=add(M,E)
    return M
def derivable(M,r):               # có đường từ câu hỏi tới đáp án đúng qua đủ mọi bước
    L=len(r['steps']);st=[(1,None)];seen=set()
    while st:
        s,v=st.pop()
        if s==L+1:
            if v is not None and any(sim(v,a) for a in r['a']+[r['gold'][-1]]): return True
            continue
        if (s,v) in seen: continue
        seen.add((s,v))
        for i,n in M:
            j=s-i
            if 0<=j<len(n)-1 and ((s==1 and j==0) or (n[j] is not None and v is not None and sim(n[j],v))): st.append((i+len(n)-1,n[-1]))
    return False
def goldmix(r,X):                 # Phần A: đoạn hỗ trợ -> fact vàng; đoạn khác -> fact gemma trích
    o=[clean(e) for e in X]
    for k,i in enumerate(r['sup']): o[i]=[]
    for k,i in enumerate(r['sup']): o[i]=o[i]+[(k+1,'-' if k==0 else r['gold'][k-1],r['gold'][k])]
    return o
if __name__=='__main__':
    import sys
    D={r['id']:r for r in json.load(open(sys.argv[1]))};L=[json.loads(l) for l in open(sys.argv[2])]
    print('n',len(L))
    for part in 'AB':
        XS=[(D[l['id']],goldmix(D[l['id']],l['ext']) if part=='A' else [clean(e) for e in l['ext']]) for l in L]
        print(part,'trần đủ memory %.2f'%(sum(derivable(full(X),r) for r,X in XS)/len(XS)),'fact/câu %.0f'%(sum(sum(map(len,X)) for _,X in XS)/len(XS)),'ký tự %.0f'%(sum(size(full(X)) for _,X in XS)/len(XS)))
        for f in (.15,.3,.45,.6):
            print('  %d%%'%(f*100),{f"{'ghép' if c else 'giữ'}-{p}":round(sum(derivable(run(X,int(f*size(full(X))),c,p),r) for r,X in XS)/len(XS),2) for c in (1,0) for p in ('long','short','old')})

"""Đối chứng không model: chỉ nhìn bảng, chọn ô ở chặng cuối. ngẫu nhiên = kỳ vọng; hậu tố = bộ cuối có đường nối ngược dài nhất (hoà thì chia đều)."""
import json,sys,re;import jr1 as X,jr1b as Y,joinlib as J,ur1 as U
Z=json.load(open('jr1b_claude.json'));D={r['id']:r for r in U.D};a=b=0;u=0
for z in Z:
    H=D[z['id']]['hops'];k=len(H);L=list({J.key(t[2]):t for t in z['T'] if t[0]==k}.values());ok=lambda t:X.ok(t[2],z['G'])
    r=sum(map(ok,L))/len(L) if L else 0
    def dep(t,i):
        if i==1:return 1+(len(J.key(t[1]))>2 and f" {J.key(t[1])} " in f" {J.key(X.nat(H[0]['q']))} ")
        return 1+max((dep(p,i-1) for p in z['T'] if p[0]==i-1 and U.same(p[2],t[1])),default=0)
    d=[(max(dep(t,k) for t in z['T'] if t[0]==k and J.key(t[2])==J.key(x[2])),x) for x in L];m=max((q for q,_ in d),default=0);S=[x for q,x in d if q==m];s=sum(map(ok,S))/len(S) if S else 0
    a+=r;b+=s;u+=len(L)==1;print(z['id'][:22],'ô chặng cuối',len(L),'ngẫu nhiên',round(r,2),'| hậu tố dài nhất',m,'/',k+1,'còn',len(S),round(s,2))
print('kỳ vọng đúng: ngẫu nhiên',round(a,1),'hậu tố',round(b,1),'| chỉ có 1 ô',u)

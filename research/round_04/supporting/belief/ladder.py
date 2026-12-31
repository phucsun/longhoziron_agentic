"""Từ mục tiêu đứng yên tới giống thật: thêm từng yếu tố. Tham số ĐÚNG được cho biết, nên đây là lợi ích tối đa của mỗi loại belief.
Mỗi vòng: tra cứu cho điểm z_c ~ N(mu·1[c=L],1); đọc hết mọi chunk (như log), thấy với xs d nếu c=L; hụt thì sang vòng sau; với xs s mục tiêu đổi sang vị trí mới.
G: với xs 1-g câu 'không đọc được' suốt (quan sát tương quan). Đo ở vòng 2–4 còn hụt: (a) số chunk tới khi gặp L; (b) AUC của điểm dự đoán 'đọc chunk này sẽ trúng'."""
import random,math,sys
import os;sys.argv=[sys.argv[0],os.path.join(os.path.dirname(os.path.abspath(__file__)),"obs_0_140.json")]
from carry2 import auc
def sim(s,d,mu,n,g,N=2500,seed=0,T=4):
    R=random.Random(seed);S={q:[0,0,[]] for q in('quên','đứng yên','lọc có đổi mục tiêu')};Y=[]
    for _ in range(N):
        L=R.randrange(n);G=R.random()<g;bs=[g/n]*n;bn=[(1-g)/n]*n;fs=bs[:];fn=bn[:]   # khối (L,G=1),(L,G=0) của belief đứng yên / có lọc
        for t in range(T):
            lr=[math.exp(mu*(R.gauss(mu if c==L else 0,1))-mu*mu/2) for c in range(n)];y=[int(c==L and G and R.random()<d) for c in range(n)]
            if t:
                q=lambda a,b:(lambda u,w:(lambda z:([x/z for x in u],[x/z for x in w]))(sum(u)+sum(w)))([x*l for x,l in zip(a,lr)],[x*l for x,l in zip(b,lr)])
                for nm,(a,b) in(('quên',([g/n]*n,[(1-g)/n]*n)),('đứng yên',(bs,bn)),('lọc có đổi mục tiêu',(fs,fn))):
                    u,w=q(a,b);m=[x+v for x,v in zip(u,w)];S[nm][0]+=1+sum(x>m[L] for x in m);S[nm][1]+=1;S[nm][2]+=[d*x for x in u]
                Y+=y
            if any(y): break
            up=lambda a,b:(lambda u,z:([x/z for x in u],[x/z for x in b]))([x*(1-d) for x in a],sum(x*(1-d) for x in a)+sum(b))
            # đưa điểm tra cứu vòng này vào belief rồi trừ phần hụt
            bs,bn=[x*l for x,l in zip(bs,lr)],[x*l for x,l in zip(bn,lr)];bs,bn=up(bs,bn);fs,fn=[x*l for x,l in zip(fs,lr)],[x*l for x,l in zip(fn,lr)];fs,fn=up(fs,fn);a,b=sum(fs),sum(fn);fs=[(1-s)*x+s*a/n for x in fs];fn=[(1-s)*x+s*b/n for x in fn]
            if R.random()<s: L=R.randrange(n)
    return {k:(v[0]/v[1],auc(v[2],Y)) for k,v in S.items()}
B=dict(s=0,d=.5,mu=1.,n=4,g=1.)
def ch(x): return sim(**(B|x),N=1500)
if __name__=='__main__':
    ST=[('gốc: đứng yên',{})]+[(f'mục tiêu đổi s={v}',dict(s=v)) for v in(.25,.5,1)]+[(f'tra cứu mạnh mu={v}',dict(mu=v)) for v in(2,3)]+[(f'reader d={v}',dict(d=v)) for v in(.2,.9)]+[('30% câu không đọc được',dict(g=.7))]+[('28 chunk',dict(n=28))]+[('giống 14K: s=.5 mu=2.5 g=.7',dict(s=.5,mu=2.5,g=.7)),('giống 112K: thêm 28 chunk',dict(s=.5,mu=2.5,g=.7,n=28)),('giống 112K, tra cứu yếu mu=1.5',dict(s=.5,mu=1.5,g=.7,n=28))]
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as e: O=list(e.map(ch,[x for _,x in ST]))
    print(f'{"":36s} thứ tự: quên | đứng yên | lọc     ## AUC dự đoán trúng: quên | đứng yên | lọc')
    for (nm,_),o in zip(ST,O): v=list(o.values());print(f'{nm:36s}',' | '.join(f'{x[0]:.2f}' for x in v),'   ##  ',' | '.join(f'{x[1]:.3f}' for x in v))

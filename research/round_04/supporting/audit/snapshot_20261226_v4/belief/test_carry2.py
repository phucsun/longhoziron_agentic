import sys;sys.argv=['x','obs_0_140.json']
import random,carry2 as K
assert abs(K.auc([.1,.4,.35,.8],[0,0,1,1])-.75)<1e-12 and K.auc([1,1],[0,1])==.5
v=[dict(det=1,s=2),dict(det=0,s=2),dict(det=0,s=3)];assert K.first(v,lambda x:x['s'])==2.5
assert K.lab((-.02,-.04,-.01),.05).startswith('không') and K.lab((-.2,-.3,-.1),.05)=='có lợi' and K.lab((-.02,-.1,.05),.05)=='chưa kết luận'
# dữ liệu giả: mục tiêu đứng yên, điểm tra cứu vô dụng, im lặng = chắc không có => lịch sử PHẢI thắng; phép đo phải thấy được
def gia(yen,n=300):
    R=random.Random(1);o=[]
    for i in range(n):
        L=R.randrange(4);S=[0]*4;H=[0]*4
        for t in range(3):
            if t and not yen: L=R.randrange(4)
            for c in range(4):
                y=int(c==L);det=int(y and R.random()<.4);non=int(det or R.random()<(.0 if not y else .3));b=R.random();o.append(dict(id=i,t=t,c=c,y=y,det=det,non=non,bm=b,loc=b,tho=b,sil=S[c],hist=H[c],miss=True,q='a'))
                S[c]+=not non;H[c]+=non
    return K.idx(o)
def kq(yen):
    X=gia(yen);tr=[x for x in X if x['id']<150];te=[x for x in X if x['id']>=150 and x['t']>0];m=K.fit(tr,'bm');return m['kap'][0],K.tb(te,lambda x:K.bay(m,x,'bm',m['kap'][0],0))-K.tb(te,lambda x:x['bm'])
a,b=kq(True),kq(False);print('mục tiêu đứng yên',a,'| mục tiêu đổi ngẫu nhiên',b);assert a[0]>0 and a[1]<-.1 and abs(b[1])<.15
print('ĐẠT')

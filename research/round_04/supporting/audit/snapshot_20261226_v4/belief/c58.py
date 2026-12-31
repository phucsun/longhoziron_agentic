"""C5', C8 (khoá trước khi mở 140–256). python3 c58.py FILE TRAIN. Mẫu: vòng ≥2 còn thiếu đoạn vàng.
C5': lần im lặng trước có tin NGOÀI điểm hiện tại, điểm cũ, độ giống, số vòng? Khớp trên TRAIN hai logistic có/không [im lặng trước, im lặng trước × độ giống]; so log-loss ghép theo câu.
C8: chunk chứa đoạn thiếu và vừa im lặng: phần dư (trúng − mức mô hình chỉ-điểm dự đoán) ở truy vấn đổi chữ (<0,4) trừ ở truy vấn gần như cũ (≥0,4)."""
import sys,json,math,random
from collections import defaultdict
import carry2 as K
from carry_fit import logit
from why_lib import tk
k='loc'
def nap(f):
    A=json.load(open(f))['CH'];T={(x['id'],x['t'],x['c']):x for x in A};o=[]
    for x in A:
        z=T.get((x['id'],x['t']-1,x['c']))
        if z and x['miss']: x['J']=K.jac(tk(z['q']),tk(x['q']));x['im']=1-z['non'];x['a']=[x[k],z[k],x['J'],min(x['t'],6)/6];x['b']=x['a']+[x['im'],x['im']*x['J']];o.append(x)
    return o
def run(te,tr):
    y=[x['det'] for x in tr];wa,wb=(logit([x[f] for x in tr],y,it=1500) for f in 'ab');d=defaultdict(list);l=lambda p,x:-math.log(p if x['det'] else 1-p)
    for x in te: d[x['id']].append(l(K.P(wb,x['b']),x)-l(K.P(wa,x['a']),x))
    c=K.boot(d,2000);Y=[x for x in tr if x['y']];w=logit([[x[k]] for x in Y],[x['det'] for x in Y],it=1000);S=[x for x in te if x['y'] and x['im']];g=defaultdict(list)
    for x in S: g[x['id']].append((x['J']>=.4,x['det']-K.P(w,[x[k]]),x['det']))
    def f(I,j=1):
        v=[a for i in I for a in g[i]];p=[a[j] for a in v if not a[0]];q=[a[j] for a in v if a[0]];return sum(p)/len(p)-sum(q)/len(q) if p and q else None
    I=list(g);r=random.Random(0);b=sorted(v for _ in range(2000) if (v:=f(r.choices(I,k=len(I)))) is not None);e=(f(I),b[len(b)//40],b[-len(b)//40]);n=lambda u:(sum(a[2] for v in g.values() for a in v if a[0]==u),sum(a[0]==u for v in g.values() for a in v))
    print("C5' log-loss thêm quan sát im lặng %+.4f [%+.4f;%+.4f]"%c,'=>','có tin riêng' if c[2]<0 else 'chưa thấy tin riêng','| hệ số im lặng, im lặng×giống',[round(a,2) for a in wb[-2:]])
    print('C8 trúng sau im lặng: đổi chữ %d/%d, gần như cũ %d/%d'%(n(False)+n(True)),'| chênh phần dư %+.2f [%+.2f;%+.2f]'%e,'=>','giữ' if e[1]>0 else 'đảo' if e[2]<0 else 'chưa kết luận')
if __name__=='__main__': run(nap(sys.argv[1]),nap(sys.argv[2]))

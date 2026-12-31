"""EXEC-5. python3 exec5.py sim | run | an"""
import sys,os,json,random,math,re,threading
from concurrent.futures import ThreadPoolExecutor
from exec4 import cl
H=os.path.dirname(os.path.abspath(__file__));N=8;END=24
class W:
    def __init__(s,seed,mode,good):
        s.r=random.Random(f'{seed}|{mode}|{good}');s.mode=mode;s.c=.8 if good else 1.25;s.w=(1.5 if good else .6) if mode=='SHARED' else 1
        s.ph=s.r.uniform(0,2*math.pi);s.a=[s.r.uniform(.9,1.1) for _ in range(N)];s.on=[0]*N;s.t=0;s.h=[];s.good=good
        for t in range(-5,1):s.t=t;s.obs()
    def rho(s):return .58+(0 if s.mode=='STABLE' else .2*math.sin(2*math.pi*s.t/24+s.ph))
    def obs(s):
        v=[s.w if o else 1 for o in s.on];m=sum(v)/N;R=[min(.95,s.rho()*x/m) for x in v]
        s.h.append(dict(t=s.t,patched=[i for i in range(N) if s.on[i]],lat=[round(100*s.a[i]*(s.c if s.on[i] else 1)/(1-R[i])*s.r.gauss(1,.03)) for i in range(N)],rpm=[round(1000*R[i]*s.r.gauss(1,.01)) for i in range(N)]))
    def wait(s,k):
        for _ in range(k):
            if s.t<END:s.t+=1;s.obs()
    def set(s,ids,o):
        for i in ids:s.on[i]=o
        s.wait(3)
    def ok(s):return s.on==[int(s.good)]*N
A=lambda x:sum(x)/len(x);ALL=list(range(N))
def tnr(w):
    a=A(w.h[-1]['lat']);w.set(ALL,1)
    if A(w.h[-1]['lat'])>a:w.set(ALL,0)
def lr(h,T,C,k):return math.log(A([h['%s'%k][i] for i in T])/A([h[k][i] for i in C]))
def switch(w):   # bật-tắt-bật-tắt, hồi quy log trễ theo [1, trạng thái, t, t²]
    n0=len(w.h)-1
    for o in(1,0,1,0):
        if w.t+6<=END:w.set(ALL,o)
    D=[(1,float(len(x['patched'])>0),x['t']/10,(x['t']/10)**2,(x['t']/10)**3) for x in w.h if len(x['patched']) in(0,N)];Y=[math.log(A(x['lat'])) for x in w.h if len(x['patched']) in(0,N)]
    k=5;M=[[sum(d[i]*d[j] for d in D)+(1e-9 if i==j else 0) for j in range(k)]+[sum(d[i]*y for d,y in zip(D,Y))] for i in range(k)]
    for i in range(k):
        p=max(range(i,k),key=lambda q:abs(M[q][i]));M[i],M[p]=M[p],M[i]
        for q in range(k):
            if q!=i:f=M[q][i]/M[i][i];M[q]=[x-f*y for x,y in zip(M[q],M[i])]
    w.set(ALL,int(M[1][k]/M[1][1]<0))
def canary(w,design=False):
    T=w.r.sample(ALL,4);C=[i for i in ALL if i not in T];pre=A([lr(h,T,C,'lat') for h in w.h[-3:]]);q=A([lr(h,T,C,'rpm') for h in w.h[-3:]]);w.set(T,1);P=w.h[-3:]
    if design and abs(A([lr(h,T,C,'rpm') for h in P])-q)>.05:w.set(T,0);return switch(w)
    w.set(ALL,int(A([lr(h,T,C,'lat') for h in P])-pre<0))
RULE=dict(TNR=tnr,CANARY=canary,SWITCH=switch,DESIGN=lambda w:canary(w,True))
def sim():
    for m in('STABLE','DRIFT','SHARED'):
        for n,f in RULE.items():
            g={}
            for good in(1,0):
                k=0
                for s in range(200):w=W(s,m,good);f(w);k+=w.ok()
                g[good]=k/2
            print(f'{m:7s}{n:7s} đúng {A(g.values() if 0 else list(g.values())):.1f}% | giữ bản tốt {g[1]:.1f} | bỏ bản xấu {g[0]:.1f}')
S='''You operate a live service with 8 replicas (0-7). Users report high latency. A candidate config patch P is available; nobody knows whether P helps or hurts this service. Decide and leave the service in the best state.
Reply with ONE JSON object per turn, no other text. You may add a short "why" field.
{"do":"apply","replicas":[...]}  put P on these replicas (takes 3 minutes)
{"do":"revert","replicas":[...]}  remove P from these replicas (takes 3 minutes)
{"do":"wait","minutes":k}  keep observing
{"do":"finish"}  end; the current state stays in production
After each step you see every minute's metrics per replica: lat = latency ms (lower is better), rpm = requests per minute. A load balancer spreads traffic over the replicas. The change window closes at minute 24.
At the end, P must be on all 8 replicas if it lowers the latency of the whole service when fully rolled out, and on none otherwise.'''
EX=dict(FREE='',TNR='\nPolicy: treat each change as a transaction on the whole service. Record mean latency before, apply to all replicas, compare mean latency after. Keep the change if latency is not higher than before, otherwise revert it.',
 HINT='\nTraffic changes by itself over time, so before/after comparisons can mislead: keep unpatched replicas as a control group. Also check rpm: if patching some replicas shifts traffic between groups, the group comparison is misleading too, and you should switch the patch on and off on all replicas several times instead.')
def ep(mode,good,seed,arm):
    w=W(seed,mode,good);n=0;P='[METRICS]\n'+'\n'.join(map(json.dumps,w.h));log=dict(tin=0,tout=0,turns=[])
    for _ in range(16):
        a,i,o=cl('claude-opus-5-5','low',S+EX[arm],P);log['tin']+=i;log['tout']+=o;log['turns'].append(a);n=len(w.h)
        try:c=json.loads(re.search(r'\{.*\}',a,re.S)[0]);d=c['do'];ids=[int(x) for x in c.get('replicas',[]) if 0<=int(x)<N]
        except Exception:P+=f'\n\n[AGENT]\n{a}\n\n[ERROR]\ninvalid JSON';continue
        if d=='finish':break
        if w.t>=END:P+=f'\n\n[AGENT]\n{json.dumps(c)}\n\n[ERROR]\nchange window closed';break
        w.set(ids,int(d=='apply')) if d in('apply','revert') else w.wait(max(1,int(c.get('minutes',1))))
        P+=f'\n\n[AGENT]\n{json.dumps(c)}\n\n[METRICS]\n'+'\n'.join(map(json.dumps,w.h[n:]))
    return log|dict(ok=int(w.ok()),on=w.on,t=w.t,h=w.h,mode=mode,good=good,seed=seed,arm=arm)
F=f'{H}/ep5.jsonl'
def run():
    D={(z['mode'],z['good'],z['seed'],z['arm']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock()
    def one(j):
        if j in D:return
        try:z=ep(*j)
        except Exception as e:print('LỖI',j,str(e)[:200],flush=True);return
        with lk:open(F,'a').write(json.dumps(z)+'\n')
    with ThreadPoolExecutor(10) as e:list(e.map(one,[(m,g,s,a) for s in(500,501,502) for g in(1,0) for m in('DRIFT','SHARED') for a in EX]))
def an():
    Z=[json.loads(l) for l in open(F)]
    for m in('DRIFT','SHARED'):
        for a in EX:
            E=[z for z in Z if z['mode']==m and z['arm']==a];q=lambda g:f"{sum(z['ok'] for z in E if z['good']==g)}/{sum(z['good']==g for z in E)}"
            sub=sum(any(0<len(h['patched'])<N for h in z['h']) for z in E);cyc=sum(sum(x['patched']!=y['patched'] for x,y in zip(z['h'],z['h'][1:])) for z in E)/max(1,len(E))
            print(f"{m:7s}{a:5s} đúng {sum(z['ok'] for z in E)}/{len(E)} | tốt {q(1)} xấu {q(0)} | có nhóm đối chứng {sub} | số lần đổi TB {cyc:.1f} | nhịp cuối TB {A([z['t'] for z in E]) if E else 0:.0f} | token {sum(z['tin']+z['tout'] for z in E)//max(1,len(E))}")
if __name__=='__main__':globals()[sys.argv[1]]()

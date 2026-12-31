"""So khop() và phân hoạch kết quả với vét cạn mọi tổ hợp lỗ, trên luật/đầu vào ngẫu nhiên. python3 ghep/vetcan.py"""
import sys,os,random,itertools,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import may
class C:
    def __init__(s,d):s.__dict__.update(d)
def r1(x,h):
    if h.a and x['q']>=h.M:return [['o','k','t',0],['o','k','s','lim']]
    t=x['p']*x['q']
    if x['q']>=h.T:t=t*(100-h.pc)//100
    if h.f:
        if t<h.FT:t=t+h.FE
    return [['o','k','t',t],['o','k','s','ok']]
def r2(x,h):
    f=lambda v:max(v,x['c']+h.K) if h.san else v
    g=lambda v:round(v*(1-h.cp/100)) if h.xa and x['st']>h.CL else v
    v=f(g(x['p'])) if h.od==0 else g(f(x['p']))
    return [['i','k','p',v]] if v!=x['cu'] else []
def r3(x,h):
    q=2*x['rp']-x['st'];q=min(max(q,h.lo),h.cap)
    if x['st']<x['rp'] and not (h.lo>h.cap):return [['p','k','q',q],['i','k','st',x['st']+q]]
    return []
S1=dict(a=(0,1),M=(3,5,7),T=(2,4,6),pc=(5,10),f=(0,1),FT=tuple(range(10,60,10)),FE=(1,2,3));X1=lambda r:dict(q=r.randint(1,8),p=r.randint(3,20))
S2=dict(san=(0,1),xa=(0,1),od=(0,1),K=tuple(range(0,12,3)),CL=(5,10,15),cp=(10,20));X2=lambda r:dict(p=r.randint(5,40),c=r.randint(3,30),st=r.randint(1,20),cu=r.randint(5,40))
S3=dict(lo=tuple(range(0,30,4)),cap=tuple(range(6,40,5)));X3=lambda r:dict(rp=r.randint(5,20),st=r.randint(1,20))
R=random.Random(1);n=loi=0;nz=0
for f,S,X in((r1,S1,X1),(r2,S2,X2),(r3,S3,X3)):
    T=[dict(zip(S,v)) for v in itertools.product(*S.values())]
    for _ in range(60):
        th=R.choice(T);xs=[X(R) for _ in range(R.randint(1,6))];O=[(0,0,x,{may.cell(q):q[3] for q in f(x,C(th))}) for x in xs]
        if R.random()<.2 and O[0][3]:k=next(iter(O[0][3]));O[0][3][k]=999
        dung={json.dumps(t) for t in T if all({may.cell(q):q[3] for q in f(x,C(t))}==e for _,_,x,e in O)}
        B,_,_=may.khop(f,O,S);co=[json.dumps(dict(zip(S,v))) for b in B for v in itertools.product(*[b[k] for k in S])];n+=1;loi+=set(co)!=dung or len(co)!=len(set(co));nz+=bool(dung)
        if B:
            x=X(R);G={}
            for b in B:
                for d,o in may.leaves(f,x,b,lambda W:json.dumps([[*q[:3],q[3].val() if isinstance(q[3],may.Sym) else q[3]] for q in may.norm(W)])):
                    for v in itertools.product(*[d[k] for k in S]):G.setdefault(o,set()).add(json.dumps(dict(zip(S,v))))
            H={}
            for t in dung:H.setdefault(json.dumps(f(x,C(json.loads(t)))),set()).add(t)
            loi+=G!=H
print('phép thử',n,'| có nghiệm',nz,'| lệch',loi)

# bốn phản ví dụ của Codex 97 (kiểm hồi quy)
import copy
def ob(rule,units,W,sp):return may.quan_sat({'w_units':units,'w_rule':rule},'w',[[{},[dict(id=1,writer='w',input={},writes=W)]]],sp)
def ng(rule,units,W,sp):
    O,t=ob(rule,units,W,sp);return [] if t else may.khop(rule,O,sp)[0]
U=lambda *v:lambda s,e:[dict(x=a) for a in v]
f=lambda x,h:[['t','c','f',1]] if h.a==x['x'] else [];S=dict(a=(0,1))
print('1a giữ cả hai:',sorted(v for b in ng(f,U(0,1),[['t','c','f',1]],S) for v in b['a'])==[0,1],'| 1b ghi trùng bị loại:',[v for b in ng(f,U(0,0),[['t','c','f',1]],S) for v in b['a']]==[1] or ng(f,U(0,0),[['t','c','f',1]],S)==[])
print('2 không mất nghiệm:',ng(lambda x,h:[['t',str(h.a),'f',1]],U(0),[['t','1','f',1]],dict(a=tuple(range(603))))==[dict(a=(1,))])
print('3 kiểu nghiêm:',ng(lambda x,h:[['t',1,'f',0],['t',1,'f',True]],U(0),[['t','1','f',1]],S)==[],ng(lambda x,h:[['t','1','f',True]],U(0),[['t','1','f',1]],S)==[])
def tang(x,h):
    x['x']+=1;int(h.a);return [['t','1','f',x['x']]]
print('4 không nhiễm nhánh:',{json.dumps(o) for _,o in may.leaves(tang,dict(x=0),S,may.norm)}=={'[["t", "1", "f", 1]]'})

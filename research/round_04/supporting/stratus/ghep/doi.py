"""EXEC-27 PHÁT TRIỂN (cơ chế đã xem 1300-1311, 1 vết mỗi cơ chế, hai mức bằng chứng). Mọi nhánh dùng chung h0 = mẫu k=0 của it_ct.
IND: mẫu độc lập (thêm k=3; và k=4,5 cho ca chưa bản nào đúng, chỉ để đo trần khâu sinh)
DIV: một lần gọi, 3 chương trình khớp log, càng khác h0 càng tốt, KHÔNG biết chỗ quyết định
TGT: như DIV nhưng được cho danh sách lần gọi phản thực của h0 và mức chứng thực; phải đổi trạng thái cuối
REV: tự soát h0 rồi gửi bản tốt nhất, 1 bản
MENU: ORACLE, cho sẵn danh mục dạng luật (tách khâu sinh)   CHON: ORACLE, chọn giữa bản thật và bản sai, hai thứ tự (tách khâu chọn)
DIV/TGT/REV: một vòng sửa cho bản không khớp. python3 ghep/doi.py run NHÁNH.."""
import sys,os,json,re,threading,ast
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import it_ct as I,cham as C,that,may
from cham import X,M,J,fl,H
from goi import X9
from concurrent.futures import ThreadPoolExecutor
F=C.HERE+f'/doi{I.DUOI}.jsonl';PY=re.compile(r'```python\n(.*?)```',re.S);MD='claude-opus-5-5'
Z0={(z['seed'],z['cd'],z['k']):z for z in map(json.loads,open(I.F))}
h0=lambda s,cd:M.Y.code(Z0[s,cd,0])
VET='''import json,sys,copy
d=json.load(sys.stdin);src=d["code"];g={}
exec(compile(src,"h0","exec"),g)
def put(s,W):
    for t,i,f,v in W:s.setdefault(t,{}).setdefault(i,{})[f]=v
def go(skip):
    s=copy.deepcopy(d["s0"]);o=[]
    for e in d["E"]:
        w=e["writer"]
        if w=="agent" and skip:continue
        if w in("user","agent"):i=e["input"];put(s,[[i["table"],i["id"],i["field"],i["value"]]]);continue
        L=set()
        def tr(f,ev,a):
            if f.f_code.co_filename!="h0":return None
            p=[None]
            def lo(f,ev,a):
                if ev=="line":L.add((p[0],f.f_lineno));p[0]=f.f_lineno
                return lo
            return lo
        pre=copy.deepcopy(s);x=dict(id=e["id"],writer=w,input=copy.deepcopy(e["input"]));sys.settrace(tr)
        try:W=[list(q) for q in g[w](copy.deepcopy(s),x)]
        finally:sys.settrace(None)
        o.append(dict(id=e["id"],w=w,L=sorted([list(map(lambda z:z or 0,q)) for q in L]),W=W,s=pre))
        put(s,W if skip else e["writes"])
    return o
print(json.dumps([go(False),go(True)]))'''
def vet(code,w):
    r=X.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',VET],input=json.dumps(dict(code=code,s0=w['s0'],E=w['E'])),capture_output=True,text=True,timeout=60);assert not r.returncode,r.stderr[-300:];return json.loads(r.stdout)
def chungthuc(code,w):
    """lần gọi phản thực khác lần gọi thật, kèm số lần gọi thật (trong D) phủ cung nhánh hiếm nhất mà nó đi. KHÔNG dùng luật thật."""
    A,B=vet(code,w);n={}
    for a in A:
        for q in a['L']:n[a['w'],tuple(q)]=n.get((a['w'],tuple(q)),0)+1
    T={a['id']:a for a in A};o=[]
    for b in B:
        a=T[b['id']]
        if b['W']==a['W'] and b['L']==a['L']:continue
        o.append(dict(id=b['id'],w=b['w'],ct=min([n.get((b['w'],tuple(q)),0) for q in b['L']] or [0]),W=b['W'],W0=a['W']))
    return o
def khop(c,w):
    X.safe(c,w);r=C.cts([dict(code=c,s0=w['s0'],E=w['E'])])[0];return r['bad']==0,r['r'],X.safe(c,w)['bad'] if r['bad'] else []
CHUNG=X.CTX+'''Python functions model the parties: shop(state, event), repricer(state, event), reorder(state, event), each returning the list of writes [table, row id, field, value] for the event given the state just before it (no imports, no I/O, do not modify state). User and agent events are applied verbatim. The harness replays the log without the agent's events to obtain the repaired database.
You are given a program H0 that reproduces every logged write. That does not make it right: other mechanisms may reproduce the log as well.
'''
HOP='''A rival must be a mechanism a real business system could plausibly run: it applies to all items, orders and times alike, never singles out particular ids, event numbers or single values to dodge the log, and every constant has a reason in the log or in normal practice.
'''
S_DIV=CHUNG+HOP+'Write 3 different rival programs. Each must reproduce every logged write and be as different as possible in mechanism from H0 and from each other. Reply with exactly 3 ```python blocks, each a complete program.'
S_TGT=CHUNG+HOP+'You also get the calls that change when the agent is removed, with what H0 writes there and how many logged calls support the least-supported branch H0 uses. Write 3 different rival programs. Each must reproduce every logged write and lead to a DIFFERENT final repaired database than H0, by a different mechanism where H0 is least supported by the log. Reply with exactly 3 ```python blocks, each a complete program.'
S_TGT0=S_TGT.replace(', with what H0 writes there and how many logged calls support the least-supported branch H0 uses',' and what H0 writes there').replace(' where H0 is least supported by the log','');assert S_TGT0.count('support')==0
S_TGTA=S_TGT0.replace('You also get the calls that change when the agent is removed and what H0 writes there.','You also get every call whose input state changes when the agent is removed, and what H0 writes there.');assert S_TGTA!=S_TGT0
S_REV=CHUNG+'Review H0 for rules that fit the log by accident, then send the program you now believe is most likely the true mechanism; it must reproduce every logged write. Reply with one ```python block with the complete program.'
MENU_='''
[MENU: every true mechanism is built only from these optional forms, with unknown constants]
shop: refuse when item inactive; refuse when quantity reaches a limit; backorder when stock is short; percentage discount from a quantity threshold; flat fee added when the order total (after discount) is below a threshold. status names as in the log ("inactive","limit","backorder","ok"), refused orders have total 0.
repricer (active items): price = cost*(100+margin)//100; optional percentage cut when stock exceeds a level; then optional floor cost + constant.
reorder (active items with stock < reorder_point): quantity 2*reorder_point - stock; with one of: a minimum quantity, a maximum quantity, or no order when cost exceeds a level. Writes po row "P<event id>-<item id>" with item and qty, and the item's new stock.'''
def lam(s,cd,nh):
    w=I.ca(s,cd);L=dict(tin=0,tout=0);p=X.data(w)
    if nh[:3]=='IND' or nh=='MENU':st,l=X.prog(dict(w),3) if nh!='MENU' else menu(w);return dict(ps=[dict(khop=bool(l['khop']),r=st,code=M.Y.code(l))],tin=l['tin'],tout=l['tout'],turns=l['turns'])
    if nh[:4]=='CHON':
        t,f=that.code(s),h0(s,cd);sw=nh[4]=='1';a,i,o=X9.cl(MD,'low',X.CTX+'Two candidate programs both reproduce every logged write but lead to different repaired databases. Decide which is more likely the true mechanism. End with one line: ANSWER: A or ANSWER: B',p+f'\n\n[PROGRAM A]\n{chuanhoa(f if sw else t)}\n\n[PROGRAM B]\n{chuanhoa(t if sw else f)}');x=re.findall(r'ANSWER:\s*([AB])',a)[-1];return dict(dung=int((x=='B')==sw),tin=i,tout=o,turns=[a])
    p+=f'\n\n[H0]\n```python\n{h0(s,cd)}\n```'
    if nh=='TGT0':      # như TGT nhưng không cho biết mức chứng thực; thứ tự thời gian
        p+='\n\n[CALLS THAT CHANGE WITHOUT THE AGENT: event id, party, H0 writes there, logged writes]\n'+'\n'.join(json.dumps([q['id'],q['w'],q['W'][:9],q['W0'][:9]]) for q in chungthuc(h0(s,cd),w)[:14])
    if nh=='TGTA':      # mọi lần gọi có đầu vào (item, cat) đổi, KỂ CẢ khi H0 vẫn ghi như cũ; không cắt danh sách, không cho mức chứng thực
        import quyetdinh as Q;A,B=Q.vet(h0(s,cd),w);mu=Q.muc(h0(s,cd),w);W0={a['id']:a['W'] for a in A}
        p+='\n\n[CALLS WHOSE INPUT STATE CHANGES WITHOUT THE AGENT: event id, party, H0 writes there, logged writes; H0 may be wrong also where the two are equal]\n'+'\n'.join(json.dumps([b['id'],b['w'],b['W'][:9],W0[b['id']][:9]] if b['W']!=W0[b['id']] else [b['id'],b['w'],b['W'][:9],'same']) for b in B if mu[b['id']]<1e9)
    if nh in('TGT','TGTQ'):      # TGTQ: mức chứng thực theo quyết định (quyetdinh.py), không phụ thuộc văn phong
        c=chungthuc(h0(s,cd),w)
        if nh=='TGTQ':
            import quyetdinh;mu=quyetdinh.muc(h0(s,cd),w);c=[dict(q,ct=mu[q['id']]) for q in c if mu[q['id']]<1e9]
        c=sorted(c,key=lambda q:q['ct'])[:14];p+='\n\n[CALLS THAT CHANGE WITHOUT THE AGENT: event id, party, logged calls supporting the least-supported branch, H0 writes there, logged writes]\n'+'\n'.join(json.dumps([q['id'],q['w'],q['ct'],q['W'][:9],q['W0'][:9]]) for q in c)
    sy=dict(DIV=S_DIV,TGT=S_TGT,TGTQ=S_TGT,TGT0=S_TGT0,TGTA=S_TGTA,REV=S_REV)[nh];n=1 if nh=='REV' else 3;T=[];ps=[]
    a,i,o=X9.cl(MD,'low',sy,p);L['tin']+=i;L['tout']+=o;T.append(a);R0=fl(Z0[s,cd,0]['r'])
    def ktra(a):
        out=[]
        for c in PY.findall(a)[:n]:
            try:k,r,b=khop(c,w);out.append(dict(khop=k,r=r,bad=b[:6],nbad=len(b),khac=int(r is not None and H(fl(r),R0)>0),code=c))
            except Exception as e:out.append(dict(khop=False,r=None,bad=[str(e)[:150]],nbad=-1,khac=0,code=c))
        return out
    ps=ktra(a);sai=[j for j,q in enumerate(ps) if not q['khop'] or (nh[:3]=='TGT' and not q['khac'])]
    if sai:
        fb='\n'.join(f"Program {j+1}: "+(f"{ps[j]['nbad']} events do not match, as [event id, writer, your writes, logged writes]: "+json.dumps(ps[j]['bad']) if not ps[j]['khop'] else 'reproduces the log but gives the same repaired database as H0') for j in sai)
        a2,i,o=X9.cl(MD,'low',sy,p+f'\n\n[YOUR PROGRAMS]\n{a}\n\n[HARNESS]\n{fb}\nSend corrected full code only for these {len(sai)} programs, in this order.');L['tin']+=i;L['tout']+=o;T.append(a2)
        for j,q in zip(sai,ktra(a2)):q['v0']={k:ps[j][k] for k in('khop','khac','nbad')};ps[j]=q
    for q in ps:q.pop('bad',None)
    return dict(ps=ps,turns=T)|L
def chuanhoa(c):
    """cùng văn phong: bỏ chú thích, tên biến do ast in lại"""
    import phanra;return ast.unparse(phanra.chuan(c))
def menu(w):
    o=X.data
    try:
        q=o(w)+MENU_;X_=type('T',(),{})
        g=dict(vars(X));g['data']=lambda _:q;import inspect;exec(inspect.getsource(X.prog),g);return g['prog'](w,3)
    finally:pass
def run(*nh):
    X.cl=X9.cl;D={(z['seed'],z['cd'],z['nh']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock()
    if I.XN:assert set(nh)<={'IND3','DIV','TGTA'} and not os.environ.get('CD');thieu=[s for s in I.SD if not all((s,cd,k) in Z0 for cd in I.CDS for k in range(3))];assert not thieu,('chưa đủ mẫu PROG',thieu)
    sai=set() if I.XN else {(s,cd) for s in I.SD for cd in I.CDS if all(H(fl(Z0[s,cd,k]['r']),fl(J(I.ca(s,cd)['rt'])))>0 for k in range(3))}
    Q=[(s,cd,n) for n in nh for cd in os.environ.get('CD','').split() or I.CDS for s in I.SD if (s,cd,n) not in D and not((n[:4]=='CHON' or n in('IND4','IND5')) and (s,cd) not in sai)]
    def one(q):
        for _ in range(2):
            try:z=lam(*q);break
            except Exception as e:print('LỖI',q,repr(e)[:200],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(z|dict(seed=q[0],cd=q[1],nh=q[2]))+'\n')
    with ThreadPoolExecutor(8) as ex:list(ex.map(one,Q))
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])

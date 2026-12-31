"""Chạy theo tập (set-valued execution): giữ CẤU TRÚC chương trình, coi hằng số của mỗi phép so sánh là khoảng chưa biết.
Kho ràng buộc: mỗi vị trí so sánh k có khoảng (lo,hi): d<=lo chắc chắn phía thấp, d>=hi chắc chắn phía cao, ở giữa thì rẽ cả hai.
Chạy trong tiến trình sandbox. Vào: danh sách việc; ra: tập trạng thái cuối."""
import sys,json,copy
INF=float('inf')
class Over(Exception):pass
def build(code):
    G={'pre':[], 'pos':0,'box':None,'cho':None}
    def g(k,a,b,op):
        lt={'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b}.get(op)
        if not(isinstance(a,(int,float)) and isinstance(b,(int,float))):return lt if lt is not None else (min if op=='min' else max)(a,b)
        d=a-b;lo,hi=G['box'].get(k,(-INF,INF))
        if d<=lo:h=False
        elif d>=hi:h=True
        else:
            c=G['cho'];i=G['pos'];G['pos']+=1
            if i==len(c):c.append(False)
            h=c[i];G['box'][k]=(lo,d) if h else (d,hi)
        # h: phía cao (trái lớn hơn phải theo ngưỡng thật)
        return {'<':not h,'<=':not h,'>':h,'>=':h,'min':b if h else a,'max':a if h else b}[op]
    ns={'__g':g};exec(code,ns);return G,ns
def outs(G,ns,e,s,box,cap):
    """mọi (kết quả ghi, hộp) của một sự kiện dưới hộp ràng buộc"""
    f=ns[e['writer']];ev=dict(id=e['id'],writer=e['writer'],input=e['input']);c=[];O=[]
    while 1:
        G['cho']=c;G['pos']=0;G['box']=dict(box)
        try:W=[list(q) for q in f(s,ev)];key=json.dumps(sorted(map(json.dumps,W)))
        except Exception as x:W=None;key='ERR'
        O.append((key,W,G['box']))
        if len(O)>cap:raise Over
        c=c[:G['pos']]
        while c and c[-1]:c.pop()
        if not c:return O
        c[-1]=True
def hull(B):
    K=set(B[0])
    for b in B[1:]:K&=set(b)
    return {k:(min(b[k][0] for b in B),max(b[k][1] for b in B)) for k in K}
def put(s,W):
    for t,i,f,v in W:
        s.setdefault(t,{}).setdefault(i,{})[f]=v
def learn(G,ns,s0,E,box,cap=3000):
    """đọc nhật ký thật: thu hẹp hộp. Trả (hộp, số sự kiện không cách chọn hằng số nào giải thích được)"""
    s=copy.deepcopy(s0);bad=0
    for e in E:
        if e['writer'] in('user','agent'):put(s,e['writes']);continue
        key=json.dumps(sorted(map(json.dumps,e['writes'])));ok=[b for k,W,b in outs(G,ns,e,s,box,cap) if k==key]
        if ok:box=hull(ok)
        else:bad+=1
        put(s,e['writes'])
    return box,bad
def query(G,ns,s0,E,skip,box,cap=3000,width=300):
    F={'':(copy.deepcopy(s0),box)}
    for e in E:
        if e['id'] in skip:continue
        N={}
        for s,b in F.values():
            if e['writer'] in('user','agent'):i=e['input'];O=[('',[[i['table'],i['id'],i['field'],i['value']]],b)]
            else:O=outs(G,ns,e,s,b,cap)
            D={}
            for k,W,bb in O:D.setdefault(k,(W,[]))[1].append(bb)
            for W,bs in D.values():
                if W is None:raise Over
                t={a:{i:dict(r) for i,r in x.items()} for a,x in s.items()};put(t,W);kk=json.dumps(t,sort_keys=True);h=hull(bs)
                N[kk]=(t,hull([N[kk][1],h])) if kk in N else (t,h)
        if len(N)>width:raise Over
        F=N
    return [s for s,_ in F.values()]
def main():
    out=[]
    for j in json.load(sys.stdin):
        r=dict(n=None,S=None,bad=None,badq=None)
        try:
            G,ns=build(j['code']);box={}
            for s0,E in j['hist']:box,r['bad']=learn(G,ns,s0,E,box);
            for q in [0]:
                if j.get('own'):box,r['badq']=learn(G,ns,j['s0'],j['E'],box)
                S=query(G,ns,j['s0'],j['E'],set(j['skip']),box);r['n']=len(S);r['h']=json.dumps(S[0],sort_keys=True) if len(S)==1 else None
                cells=[{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()} for s in S];K=set().union(*cells)
                r['S']=[[list(k),c.get(k)] for c in cells[:1] for k in K if all(x.get(k,'∅')==c.get(k,'∅') for x in cells)];r['K']=len(K);r['amb']=[list(k) for k in K if any(x.get(k,'∅')!=cells[0].get(k,'∅') for x in cells)]
                r['ambval']=[[x.get(tuple(k),'∅') for x in cells[:40]] for k in r['amb']]
        except Over:r['n']=-1
        out.append(r)
    print(json.dumps(out))
if __name__=='__main__':main()

"""Kiểm máy: thư viện viết tay đúng họ exec15 (ORACLE, chỉ để kiểm mã). So với chinhxac 'đúng họ'. python3 ghep/thu_may.py N"""
import sys,os,json,random
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import may,exec15 as M,exec13 as E
from concurrent.futures import ProcessPoolExecutor
CODE='''
SPACE={"shop":{"het":[0,1],"ina":[0,1],"lim":[0,1],"phi":[0,1],"T":list(range(3,10)),"pc":[5,10,20],"M":list(range(9,13)),"FE":list(range(5,40)),"FT":list(range(80,400))},
"repricer":{"san":[0,1],"xa":[0,1],"K":list(range(8,60)),"CL":list(range(40,81)),"cp":[10,20,30]},"reorder":{"O":["lo","tran","dat"],"lo":list(range(12,30)),"cap":list(range(18,45)),"cx":list(range(150,260))}}
def shop_units(s,e):
    i=e["input"];it=s["item"][i["item"]];return [dict(o=i["order"],item=i["item"],q=i["qty"],p=it["price"],st=it["stock"],a=it["active"])]
def shop_rule(x,h):
    W=lambda t,u:[["ord",x["o"],"item",x["item"]],["ord",x["o"],"qty",x["q"]],["ord",x["o"],"total",t],["ord",x["o"],"status",u]]
    if h.ina and not x["a"]:return W(0,"inactive")
    if h.lim and x["q"]>=h.M:return W(0,"limit")
    if h.het and x["st"]<x["q"]:return W(0,"backorder")
    t=x["p"]*x["q"]
    if x["q"]>=h.T:t=t*(100-h.pc)//100
    if h.phi and t<h.FT:t=t+h.FE
    return W(t,"ok")+[["item",x["item"],"stock",x["st"]-x["q"]]]
def repricer_units(s,e):return [dict(k=k,c=x["cost"],m=s["cat"][x["cat"]]["margin"],st=x["stock"],p=x["price"]) for k,x in s["item"].items() if x["active"]]
def repricer_rule(x,h):
    p=x["c"]*(100+x["m"])//100
    if h.xa and x["st"]>h.CL:p=p*(100-h.cp)//100
    if h.san:p=max(p,x["c"]+h.K)
    return [["item",x["k"],"price",p]] if p!=x["p"] else []
def reorder_units(s,e):return [dict(id=e["id"],k=k,c=x["cost"],st=x["stock"],rp=s["cat"][x["cat"]]["reorder_point"]) for k,x in s["item"].items() if x["active"]]
def reorder_rule(x,h):
    if x["st"]>=x["rp"]:return []
    if h.O=="dat" and x["c"]>h.cx:return []
    q=2*x["rp"]-x["st"]
    if h.O=="lo":q=max(q,h.lo)
    elif h.O=="tran":q=min(q,h.cap)
    n=f"P{x['id']}-{x['k']}";return [["po",n,"item",x["k"]],["po",n,"qty",q],["item",x["k"],"stock",x["st"]+q]]
'''
fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
def one(a):
    s,j,V0=a;P=M.rules(s)[0];h=E.nw(P,s);v=E.nw(P,V0+j);J=lambda z:json.loads(json.dumps(z));t=may.time.time()
    r=may.chay(J(dict(code=CODE,logs=[[h['s0'],h['E']],[v['s0'],v['E']]],s0=v['s0'],E=v['E'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'])));t=may.time.time()-t
    if 'R' not in r:return dict(s=s,j=j,info=r,t=t)
    rt=json.dumps(J(v['rt']),sort_keys=True);return dict(s=s,j=j,n=len(r['R']),co=any(json.dumps(x,sort_keys=True)==rt for x,_ in r['R']),dau=json.dumps(r['R'][0][0],sort_keys=True)==rt,t=t)
if __name__=='__main__':
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:R=list(ex.map(one,[(s,j,V0) for V0,ss in((8000,range(1100,1112)),(10000,range(1300,1312)),(11000,range(1400,1412))) for s in ss for j in range(0,20,int(sys.argv[2]))]))
    B=[r for r in R if 'n' not in r];print('ca',len(R),'lỗi/tràn',len(B),json.dumps(B[:2])[:600]);G=[r for r in R if 'n' in r];print('sự thật nằm trong tập:',sum(r['co'] for r in G),'/',len(G),'| một thế giới:',sum(r['n']==1 for r in G),'| thế giới nặng nhất đúng:',sum(r['dau'] for r in G),'| số thế giới lớn nhất',max(r['n'] for r in G),'| giây TB',round(sum(r['t'] for r in G)/len(G),2),'max',round(max(r['t'] for r in G),1))

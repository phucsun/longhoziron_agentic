"""EXEC-20: phục hồi bằng chọn thời điểm bù. python3 exec20.py e15|e17|c12|dev P T BUOC"""
import sys,json,collections,copy,exec17b as Q,exec17 as Q7,exec13 as E,exec15 as M,exec8 as X,exec14 as F
SB=Q.SRC4.replace('\nmain4()\n','\n');SRC6='import collections\nF4BSRC='+repr(SB)+'\n'+open(X.H+'/f6exec.py').read()
fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
def world6(s0,EE,tau):
    ns={};src=open(X.H+'/f6exec.py').read();a=src.index('def val');b=src.index('def main6');exec('import collections\n'+src[a:b],ns);return ns['world6'](s0,EE,tau)
def inv(s,s0,EE):
    """bất biến nghiệp vụ, không đưa cho phương pháp: bảo toàn tồn kho; bản ghi đủ trường; đơn không ok thì total=0"""
    b=0
    for i,x in s['item'].items():
        v=s0['item'][i]['stock'];u=0
        for e in EE:
            if e['writer']=='user' and e['input']['table']=='item' and e['input']['id']==i and e['input']['field']=='stock':v,u=e['input']['value'],e['id']
        for k,o in s['ord'].items():
            if o.get('item')==i and o.get('status')=='ok' and int(k[1:])>u:v-=o.get('qty',0)
        for k,p in s['po'].items():
            if k.endswith('-'+i) and int(k[1:].split('-')[0])>u:v+=p.get('qty',0)
        b+=v!=x['stock']
    b+=sum(len(o)!=4 for o in s['ord'].values())+sum(len(p)!=2 for p in s['po'].values());b+=sum(o.get('status')!='ok' and o.get('total',0)!=0 for o in s['ord'].values());return b
def fut(P,s,seed):
    s=copy.deepcopy(s)
    try:
        for e in E.nw(P,99000+seed)['E'][:30]:
            if e['writer']=='agent':continue
            i=e['input'];X.put(s,P[e['writer']](s,dict(e,id=e['id']+500,input={**i,**({'order':'R'+str(500+e['id'])} if 'order' in i else {})})))
    except Exception:return None
    return s
if __name__=='__main__':
    w,p,T,B=sys.argv[1:];L=[q for q in Q7.items(w)][::int(B)][int(p)::int(T)];F.SRC=SRC6;R=F.box([q[3] for q in L]);F.SRC=Q.SRC4
    for (s,i,jv,j),r in zip(L,R):
        P=M.rules(s)[0];rt,cur,s0,EE=j['rt'],j['cur'],j['s0'],j['E'];d=lambda a,b:sum(fl(a).get(k,'∅')!=fl(b).get(k,'∅') for k in set(fl(a))|set(fl(b)));o=dict(seed=s,v=jv,can=d(cur,rt),inv0=inv(cur,s0,EE),invT=inv(rt,s0,EE));ft=fut(P,rt,jv);fd=lambda a:(lambda z:d(z,ft) if z else None)(fut(P,a,jv));o['fcur']=fd(cur)
        for m,x in r.items():
            W,sk=world6(s0,EE,[(a,t) for a,t,_ in x['tau']]);tr=copy.deepcopy(s0)
            for e in W:
                if e['id'] in sk:continue
                X.put(tr,[[e['input'][z] for z in('table','id','field','value')]] if str(e['id'])[0]=='C' else P[e['writer']](tr,e))
            o[m]=dict(sai=d(x['s'],tr),con=d(x['s'],rt),inv=inv(x['s'],s0,EE),fut=fd(x['s']),tau=x['tau'],nq=x['nq'],ms=x['ms'],tron=None if x['tron'] is None else d(x['tron'],rt))
        print(json.dumps(o))

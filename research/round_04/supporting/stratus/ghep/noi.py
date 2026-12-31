"""Chế độ nối tiếp: gặp lần lượt 20 vết; khi giả thuyết không khớp vết hiện tại thì gọi LLM sửa (tối đa 2 vòng mỗi vết), giữ kết quả cho vết sau. HAI PHÍA cùng giao thức, cùng dữ liệu:
 tv: thư viện + phản hồi là lõi xung đột.  ct: một chương trình + phản hồi là các sự kiện lệch (như PROG).
 python3 ghep/noi.py tv|ct NGUON.jsonl RA.jsonl V0 SEED.."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cham as C,goi as G,json,re,threading,time
from goi import X,X9,E,M
from concurrent.futures import ThreadPoolExecutor
J=C.J;PY=re.compile(r'```python\n(.*?)```',re.S)
def do_tv(code,h,v):
    r=G.box([dict(code=code,logs=[[h['s0'],h['E']],[v['s0'],v['E']]],s0=v['s0'],E=v['E'],skip=[e['id'] for e in v['E'] if e['writer']=='agent'])],gio=240)[0];return r,(sum(z.get('hop',0)>0 for z in r['info'].values()) if 'R' in r or not all(z.get('hop',0)>0 for z in r['info'].values()) else 2)
def fb_tv(r):
    o='replay without the agent failed or produced too many outcomes; make the space more compact: '+str(r.get('loi',''))[:200] if all(z.get('hop',0)>0 for z in r['info'].values()) else ''
    for w,z in r['info'].items():
        if z.get('hop'):continue
        o+=f'\n{w}: '+(f"error {z['loi']}" if 'loi' in z else 'too many surviving combinations to track; make the space more compact' if 'tran' in z else 'logged writes that no member can produce: '+json.dumps(z['thua']) if z.get('thua') else 'no member of your space reproduces these logged decisions together, as [log (0 = first, 1 = second), event id, x, logged writes]; a form of rule is missing or a range is too narrow:\n'+'\n'.join(map(json.dumps,z['xd'][:10])))
    return o
def do_ct(code,h,v):
    a,b=C.cts([dict(code=code,s0=w['s0'],E=w['E']) for w in(h,v)]);return (a,b),(a['bad'],b['bad'])
def fb_ct(code,h,v):
    o=''
    for n,w in((0,h),(1,v)):
        try:b=X.safe(code,w)['bad']
        except Exception as e:o+=f'\nlog {n}: failed {str(e)[:200]}';continue
        if b:o+=f"\nlog {n}: {len(b)} events do not match. First ones, as [event id, writer, your writes, logged writes]:\n"+'\n'.join(map(json.dumps,b[:8]))
    return o
diem=lambda b:sum(1e6 if x<0 else x for x in b)      # lỗi thực thi xếp sau mọi kết quả hợp lệ
def two(h,v):return X.data(h)+'\n\n===== SECOND LOG (same parties and rules, another period) =====\n'+X.data(v)
def chuoi(kind,s,code,V0,fn,lk,nv=20):
    P=M.rules(s)[0];h=J(E.nw(P,s))
    for j in range(nv):
        v=J(E.nw(P,V0+j));t0=time.time();tin=tout=goi=0;log=[];err=None
        if kind=='tv':r,ok=do_tv(code,h,v);xong=ok==3
        else:r,ok=do_ct(code,h,v);xong=ok==(0,0)
        truoc=xong;p=two(h,v);cu=code
        for k in range(2):
            if xong:break
            try:
                f=fb_tv(r) if kind=='tv' else fb_ct(code,h,v);a,i,o=X9.cl('claude-opus-5-5','low',G.SYS if kind=='tv' else X.P_SYS,p+f"\n\n[YOUR CODE]\n```python\n{cu}\n```\n\n[HARNESS]\n{f}\nSend corrected full code for all parties"+('. Keep the existing options and add what is missing.' if kind=='tv' else ' that matches both logs.'));tin+=i;tout+=o;goi+=1;c=PY.findall(a)[-1];cu=c
                if kind=='tv':G.an_toan(c);r2,ok2=do_tv(c,h,v)
                else:X.safe(c,h);r2,ok2=do_ct(c,h,v)
            except Exception as e:log.append(repr(e)[-200:]);cu=code;continue
            log.append(ok2)
            if (ok2>ok if kind=='tv' else diem(ok2)<diem(ok)):code,r,ok=c,r2,ok2
            cu=code;xong=ok==3 if kind=='tv' else ok==(0,0)
        cur,rt=C.fl(v['st']),C.fl(v['rt']);z=dict(seed=s,v=j,kind=kind,truoc=int(truoc),xong=int(xong),goi=goi,tin=tin,tout=tout,log=log,giay=round(time.time()-t0,1),code=code,can=C.H(cur,rt))
        if kind=='tv':
            z['info']=r['info']
            if 'R' in r:
                R=[(C.fl(x),p) for x,p in r['R']];L=C.luat(R,cur);z|=dict(n=len(R),co=int(any(C.H(x,rt)==0 for x,_ in R)),tin_cay=L.pop('tin'),out={n:[list(k)+[x] for k,x in o.items()] for n,o in L.items()})
            else:z|=dict(n=0,co=0,out={})
        else:z['out']={'r':[list(k)+[x] for k,x in C.fl(r[1]['r']).items()]} if r[1]['r'] else {}
        with lk:open(fn,'a').write(json.dumps(z)+'\n')
if __name__=='__main__':
    kind,src,fn,V0=sys.argv[1:5];H_=C.HERE+'/';S=[int(x) for x in sys.argv[5:]];Z={z['seed']:z for z in map(json.loads,open(H_+src)) if z['k']==0};lk=threading.Lock();done=set()
    if os.path.exists(H_+fn):
        done={s for s,n in __import__('collections').Counter(z['seed'] for z in map(json.loads,open(H_+fn))).items() if n>=20}
        if any(z['seed'] not in done and z['seed'] in S for z in map(json.loads,open(H_+fn))):raise SystemExit('có cơ chế chạy dở trong '+fn+': dùng tệp mới')
    def g(s):
        try:chuoi(kind,s,Z[s]['code'] if kind=='tv' else M.Y.code(Z[s]),int(V0),H_+fn,lk)
        except Exception as e:print('LỖI',kind,s,repr(e)[-400:],flush=True)
    with ThreadPoolExecutor(6) as ex:list(ex.map(g,[s for s in S if s not in done]))

"""Phân loại 539 ca bị bác: ở sự kiện bác ĐẦU TIÊN, luật thật đi nhánh nào, chương trình có gì, vết nguồn đã từng thấy nhánh đó chưa."""
import json,collections,sys,exec8 as X,exec10 as X10,exec11 as Y,exec13 as E,exec13b as B
src=open('setexec2.py').read().split('def main():')[0]+'''
for j in json.load(sys.stdin):
    G,ns=build(j['code']);box,_=learn(G,ns,j['s0h'],j['H'],{});s=copy.deepcopy(j['s0']);R=[];s1=None
    for n,e in enumerate(j['E']):
        if e['writer'] not in('user','agent'):
            O=outs(G,ns,e,s,box,3000);ok=[b for k,W,b in O if W is not None and eff(W)==eff(e['writes'])]
            if ok:box=hull(ok)
            else:R.append([n,[W for k,W,_ in O][:1][0]]);
        put(s,e['writes'])
    print(json.dumps(R))
'''
Z=[z for z in map(json.loads,open(X10.F)) if z['arm']=='PROG' and z['khop']];J=[];K=[]
def paths(P,hit,s0,E,cap,CL):
    s=X.copy.deepcopy(s0);out=[]
    for e in E:
        hit.clear();P[e['writer']](s,e);g=set(hit)
        if e['writer']=='reorder':
            q=[2*s['cat'][x['cat']]['reorder_point']-x['stock'] for x in s['item'].values() if x['active'] and x['stock']<s['cat'][x['cat']]['reorder_point']]
            if any(a<=cap for a in q):g.add('uncap')
        out.append(g);X.put(s,e['writes'])
    return out
info=[]
for i,z in enumerate(Z):
    P,hit,par=X10.rules(z['seed']);w=X10.clean(X10.world(z['seed']));src_h=set().union(*paths(P,hit,w['s0'],w['E'],par['CAP'],par['CL']))
    for v in range(20):
        q=E.nw(P,7000+v);J.append(dict(code=Y.inst(Y.code(z)),s0h=w['s0'],H=w['E'],s0=q['s0'],E=q['E']));info.append((i,z['seed'],src_h,q,paths(P,hit,q['s0'],q['E'],par['CAP'],par['CL'])))
r=E.subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',src],input=json.dumps(J),capture_output=True,text=True);assert not r.returncode,r.stderr[-400:]
R=[json.loads(l) for l in r.stdout.splitlines()];C=collections.Counter();N=collections.Counter();kinds=collections.Counter();progs=collections.defaultdict(set)
for rr,(i,seed,sh,q,pt) in zip(R,info):
    if not rr:continue
    c=Y.code(Z[i]);ks=[]
    for n,W in rr:
        e=q['E'][n];t={(a,b,f):v for a,b,f,v in e['writes']};a={(x,b,f):v for x,b,f,v in (W or [])};df={k for k in set(t)|set(a) if t.get(k)!=a.get(k)};h=pt[n]
        if e['writer']=='shop' and 'backorder' in h:
            k='shop: hết hàng | '+('chương trình CÓ nhánh, nội dung khác' if "backorder" in c or 'rejected' in c or ('["stock"] <' in c or '["stock"] >=' in c or 'stock <' in c) else 'chương trình THIẾU nhánh');nh='backorder'
        elif e['writer']=='shop':k='shop: '+','.join(sorted({x[2] for x in df}));nh=('bulk' if 'bulk' in h else '')+('review' if 'review' in h else '')
        elif e['writer']=='reorder':k='reorder: '+('chạm trần, ' if 'cap' in h else 'không chạm trần, ')+('chương trình có min/if trần' if 'min(' in c[c.find('def reorder'):] or 'CAP' in c else 'chương trình không có trần');nh=next((u for u in ('cap','uncap') if u in h and u not in sh),'cap' if 'cap' in h else 'uncap')
        else:k='repricer: giá';nh='clear' if 'clear' in h else ''
        ks.append(k+(' | vết nguồn CHƯA thấy nhánh thật này' if nh in('uncap','backorder','cap','clear','bulk','review','reorder') and nh not in sh else ' | vết nguồn ĐÃ thấy nhánh thật này'))
    C[ks[0]]+=1;N[len(rr)]+=1;kinds[len(set(ks))]+=1;progs[ks[0]].add((i,seed))
print('bị bác',sum(C.values()))
for k,n in C.most_common():print(n,k,'| chương trình',len(progs[k]),'cơ chế',len({x[1] for x in progs[k]}))
print('số sự kiện bị bác mỗi ca',sorted(N.items()));print('số loại lỗi khác nhau mỗi ca',dict(kinds))
print('sees',{z['seed']:None for z in Z}.keys())
print('--- repricer/total bị bác dù nhánh đã thấy: theo chương trình')
D=collections.Counter()
for rr,(i,seed,sh,q,pt) in zip(R,info):
    if rr and q['E'][rr[0][0]]['writer'] in('repricer',) :
        n,W=rr[0];e=q['E'][n];t={(a,b,f):v for a,b,f,v in e['writes']};a={(x,b,f):v for x,b,f,v in W};D[seed,Z[i]['k']]+=1
        if D[seed,Z[i]['k']]==1:
            s=X.copy.deepcopy(q['s0'])
            for g in q['E'][:n]:X.put(s,g['writes'])
            print(seed,Z[i]['k'],[(k[1],'thật',t.get(k),'chương trình',a.get(k),'tồn',s['item'][k[1]]['stock'],'giá cũ',s['item'][k[1]]['price']) for k in set(t)|set(a) if t.get(k)!=a.get(k)][:3])
print(D)

"""Sửa từng phần ở các ca F2 mơ hồ: chỉ ghi ô được chứng nhận, ô khác giữ như hiện tại; rồi cho hệ thống THẬT chạy tiếp 30 sự kiện. (Luật thật chỉ dùng để chấm.) python3 mot_phan.py TEP HAT_VET0"""
import sys,json,collections,exec13 as E,exec10 as X10,exec8 as X
C=collections.Counter();fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
for r in map(json.loads,open(sys.argv[1])):
    if not r.get('cells') or r.get('bac') or not r.get('nc'):continue
    P=X10.rules(r['seed'])[0];v=E.nw(P,int(sys.argv[2])+r['v']);cur=fl(E.J(v['st']));T=fl(E.J(v['rt']));cert={tuple(k[:3]):k[3] for k in r['cells']};mix=dict(cur)
    for k,x in cert.items():
        if x=='∅':mix.pop(k,None)
        else:mix[k]=x
    # nhóm đồng ghi: các ô do cùng một sự kiện (và cùng dòng hàng) ghi trong nhật ký thật hoặc phản thực
    amb=(set(cur)|set(T))-set(cert)-{k for k in r['cells'] and [] or []};amb={k for k in (set(cur)|set(T)) if k not in cert};need=[k for k in cert if cur.get(k,'∅')!=cert[k]]
    g=collections.defaultdict(set)
    for skip in((),('agent',)):
        s=X.copy.deepcopy(v['s0'])
        for e in v['E']:
            if e['writer'] in skip:continue
            W=P[e['writer']](s,e);X.put(s,W);B=collections.defaultdict(set)
            for t,i,f,_ in W:B[str(i).split('-')[-1] if not e['input'] else 0].add((t,i,f))
            for b in B.values():
                for k in b:g[k]|=b
    bad=[k for k in need if g[k]&amb];C['ca']+=1;C['ô cần sửa đã chứng nhận']+=len(need);C['  trong đó đồng ghi với ô mơ hồ']+=len(bad);C['ca có trạng thái nửa vời']+=bool(bad)
    # chạy tiếp
    def go(d,cells):
        s=X.copy.deepcopy(v['rt'] if d is T else v['st'])
        if d is not T:
            s={t:{} for t in('cat','item','ord','po')}
            for (t,i,f),x in d.items():s[t].setdefault(i,{})[f]=x
        try:
            for e in E.nw(P,99000+r['v'])['E']:
                if e['writer']=='agent':continue
                e=dict(e,id=e['id']+500,input={**e['input'],**({'order':'Z'+e['input']['order']} if 'order' in e['input'] else {})})
                if e['id']>530:break
                X.put(s,P[e['writer']](s,e))
        except Exception:return None
        return fl(s)
    a=go(T,0)
    for nm,d in(('không sửa',cur),('sửa từng ô',mix),('chỉ sửa nhóm trọn vẹn',{**{k:x for k,x in cur.items()},**{k:cert[k] for k in need if k not in bad and cert[k]!='∅'}} if 1 else 0)):
        if nm.startswith('chỉ'):
            for k in need:
                if k not in bad and cert[k]=='∅':d.pop(k,None)
        C[nm+' | ô sai ngay']+=sum(d.get(k,'∅')!=T.get(k,'∅') for k in set(d)|set(T));C[nm+' | ô chứng nhận sai ngay']+=sum(d.get(k,'∅')!=T.get(k,'∅') for k in cert)
        b=go(d,0)
        if b is None:C[nm+' | LỖI khi chạy tiếp']+=1;continue
        C[nm+' | ô sai sau 30 sự kiện']+=sum(a.get(k,'∅')!=b.get(k,'∅') for k in set(a)|set(b));C[nm+' | ô từng đúng bị hỏng lại']+=sum(d.get(k,'∅')==T.get(k,'∅') and a.get(k,'∅')!=b.get(k,'∅') for k in cert)
for k,n in C.items():print(n,k)

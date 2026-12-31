"""P6 đúng định nghĩa khoá, trên B1: câu B1f sai, G đúng VÀ (câu trích không mang từ nào của tên chủ thể và truy vấn cũng không nhắc; HOẶC trigger.py báo tên cùng khớp chưa xuất hiện trong phản hồi)."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from p5a_p6 import *;import trigger as TR
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))};nz=lambda t:set(norm(re.sub(r'\([^)]*\)','',t)).split())
def defect(e):
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);a=b=0
    for r in e['A']['rounds']:
        for g,d in r['found'].items():
            k=K[int(g[6:])];w=set(norm(str(d.get('evidence'))+' '+str(d.get('answer'))+' '+r['q']).split());ps=paras(str(d.get('evidence') or ''),k);a|=any(not nz(p.split('\n')[0])&w for p in ps)
        for i,t in enumerate(r['raw']):
            for x,rv in TR.fire(r['q'],TR.titles(K[i])):b|=any(norm(u) not in norm(t) for u in [x]+rv)
    return a,b
D={e['id']:defect(e) for e in E}
for m in('sub_em','strict'):
    for n,X in(('tất cả',E),('99–256',E[98:]),('hqa',[e for e in E if e['set']=='hqa']),('2wiki',[e for e in E if e['set']=='2wiki'])):
        C=[e['id'] for e in X if not f(e,m) and e['G'][m] and any(D[e['id']])];O=[e for e in X if f(e,m)];print(m,n,'| P6',W(len(C),len(X)),'| khuyết tật ở câu ĐÚNG',W(sum(any(D[e['id']]) for e in O),len(O)));n=='tất cả' and print('   ',[(i,D[i]) for i in C])

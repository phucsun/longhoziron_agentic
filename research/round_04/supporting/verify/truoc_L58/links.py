"""Kiểm từng mắt xích trước khi nhận đáp án. Model chỉ LIỆT KÊ mắt xích và trỏ tới mảnh; MÃ gán trạng thái bằng đối chiếu chuỗi, không hỏi model 'đã đủ chưa'.
VERIFIED: giá trị nằm nguyên văn trong câu trích được trỏ tới (hoặc đoạn nguồn của nó) · INFERRED: có trỏ mảnh nhưng giá trị không có ở đó · UNVERIFIED: mảnh không truy được về đoạn nguồn nào
CONTRADICTED: model trỏ ra mảnh nói khác · MISSING: không trỏ mảnh hoặc không có giá trị.  Giới hạn: VERIFIED chỉ bảo đảm giá trị có thật trong nguồn, không bảo đảm đúng quan hệ."""
import json,re
from run import norm
VER=('A proposed answer must be checked before it is accepted. List the facts that must hold for it to be right, in order from the question to the answer. Do not judge the answer and do not use outside knowledge.',
 'Write only a JSON list with 1 to 4 items, one per fact: [{"need": "a short standalone question for this single fact, naming its entity", "value": "the shortest answer to it", "fragment": number of the evidence item whose quote states it or null, "against": number of an evidence item whose quote says otherwise or null}].')
VERQ=('Break the question into the single facts that must be looked up to answer it, in order. Take the facts from the question alone: every condition in the question must appear in one of them. Then fill each fact using only the quotes. Do not use outside knowledge.',
 'Write only a JSON list with 1 to 4 items, one per fact: [{"need": "a short standalone question for this single fact, using names already found instead of descriptions", "value": "the shortest answer that a quote states for exactly this fact, or null", "fragment": number of that quote or null, "against": number of a quote that says otherwise or null}]. The value of the last item must answer the question.')
def frags(R):
    o=[];s=set()
    for x in R:
        for a,d in x['found'].items():
            e=str(d.get('evidence') or d.get('raw_response') or '');k=(norm(e),norm(str(d.get('answer') or '')))
            if k not in s:s.add(k);o.append((int(a.split('_')[1]),d,e))
    return o
def prompt(q,F,cand):
    ev='\n'.join(f'{i}. quote: {e} | answer: {d.get("answer")}' for i,(_,d,e) in enumerate(F,1)) or '(none)'
    return ev if cand is None else ev+f'\n\n# Proposed answer\n{cand or "(none yet)"}'
def parse(t):
    m=re.search(r'\[.*\]',t,re.S)
    try:z=json.loads(m[0])
    except Exception:
        z=[]
        for s in re.findall(r'\{[^{}]*\}',t):
            try:z.append(json.loads(s))
            except Exception:pass
    z=[x for x in z if isinstance(x,dict) and str(x.get('need') or '').strip()][:4] if isinstance(z,list) else [];return z or None
def states(Z,F,ix):
    idx=lambda v:(int(v) if str(v).strip().isdigit() and 1<=int(v)<=len(F) else None);o=[]
    for x in Z:
        k,g,v=idx(x.get('fragment')),idx(x.get('against')),norm(str(x.get('value') or ''));bad=not v or v in('unknown','null','none','not stated','not found')
        if g and g!=k and not bad:s='CONTRADICTED'
        elif bad or not k:s='MISSING'
        else:
            c,d,e=F[k-1];J=ix.src(d,c);s='VERIFIED' if f' {v} ' in f' {norm(e)} ' or any(f' {v} ' in f' {ix.n[j]} ' for j in J) else 'INFERRED'
            if not J:s='UNVERIFIED'
        o.append(dict(need=str(x['need'])[:300],value=str(x.get('value') or '')[:200],frag=k,state=s))
    return o
def differs(S,cand):   # đáp án dự kiến có khác giá trị của mắt xích cuối không (chỉ khi mắt xích cuối đã vững)
    a,b=norm(S[-1]['value']),norm(cand or '')
    return bool(S and S[-1]['state']=='VERIFIED' and a and b and f' {a} ' not in f' {b} ' and f' {b} ' not in f' {a} ')
SAY=dict(VERIFIED='stated in the quoted source',INFERRED='NOT stated in the quote it relies on, only inferred',UNVERIFIED='its quote could not be found in any source',CONTRADICTED='another quote says otherwise',MISSING='no evidence found')
def show(S):return 'Check of the facts behind your answer:\n'+''.join(f'- {x["need"]} -> {x["value"] or "?"}: {SAY[x["state"]]}\n' for x in S)+'\n' if S else ''
def target(S,ix,seen,rest,n=5):   # mỗi mắt xích chưa vững góp đoạn đứng đầu theo CÂU HỎI CON của nó (không ghép câu hỏi gốc); còn chỗ thì bù bằng truy vấn chung
    o=[];R=[]
    for x in S or []:
        if x['state']!='VERIFIED':s=ix(x['need']);R.append([j for j in sorted(range(ix.N),key=lambda j:-s[j]) if s[j]>0 and j not in seen])
    lim=min(n,3 if len(R)==1 else n)   # một mắt xích thiếu: tối đa 3 đoạn nhắm, 2 đoạn chung
    while R and len(o)<lim:
        k=len(o)
        for r in R:
            c=next((j for j in r if j not in o),None)
            if c is not None and len(o)<lim:o.append(c)
        if len(o)==k:break
    nt=len(o);return (o+[j for j in rest if j not in o])[:n],nt

def entity(A,ix,seen,rest,n=5,m=3):   # mỗi đáp án con là một truy vấn riêng, xoay vòng tới m đoạn; còn lại theo truy vấn chung
    A=[a for a in {norm(a):a for a in A if norm(a) and norm(a) not in('unknown','none','null')}.values()];Rk=[[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if s[j]>0 and j not in seen] for s in map(ix,A)];o=[]
    while len(o)<m:
        k=len(o)
        for r in Rk:
            c=next((j for j in r if j not in o),None)
            if c is not None and len(o)<m:o.append(c)
        if len(o)==k:break
    return (o+[j for j in rest if j not in o])[:n]

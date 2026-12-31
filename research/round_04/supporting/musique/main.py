import json,sys,time,re
from concurrent.futures import ThreadPoolExecutor
from ext import show
from ext2 import chat,nz
from arms import *
M4='gemma3:4b'
def render(M):
    o=[]; M=sorted(M,key=lambda p:-len(p[1]))   # chuỗi dài lên trước, như nhau cho mọi nhánh
    for i,n in M:
        s=[];h=0
        while h<len(n)-1:
            t=h+1
            while n[t] is None: t+=1
            qs=' then '.join(f'({i+x})' for x in range(h,t)); s.append(f'{qs}'+('' if i+h==1 else f' with [X] = {n[h]}')+f' -> {n[t]}');h=t
        o.append('; '.join(s))
    return '\n'.join(o)
def read(r,notes):
    o=chat(M4,f'''Sub-questions, to be answered in order; [X] is the answer to the previous one:
{show(r['steps'])}

Notes collected from a document ("(2) then (3) with [X] = A -> B" means: starting from A, answering (2) and then (3) gives B). Some notes are irrelevant:
{notes or '(empty)'}

Follow the sub-questions in order using the notes, in at most 40 words. Then write the final line "Answer: <short answer to the last sub-question>".''',110)
    return o.split('Answer:')[-1].strip(' .\n*') if 'Answer:' in o else o[-60:]
def rewrite(r,X,B):
    m=''
    for E in X:
        if not E: continue
        c=render([(s,['Q' if s==1 else h,t]) for s,h,t in E])
        o=chat(M4,f'''You keep short notes while reading a document in parts.
Sub-questions, to be answered in order; [X] is the answer to the previous one:
{show(r['steps'])}
Current notes:
{m or '(empty)'}
New notes:
{c}
Useful names may only be identified later. Merge linked notes, keep what may matter, drop the rest. Write the updated notes in the same format, at most {B} characters. Output only the notes.''',B//2)
        L=[];n=0
        for l in o.splitlines():
            if n+len(l)+1>B: break
            L.append(l);n+=len(l)+1
        m='\n'.join(L)
    return m
def direct(r):
    d='\n'.join(r['P']); return chat8(f"{d}\n\nQuestion: {r['q']}\nAnswer with a short phrase only.")
def chat8(u):
    import urllib.request
    d=dict(model=M4,messages=[dict(role='user',content=u)],stream=False,keep_alive='20m',options=dict(num_predict=30,temperature=0,num_ctx=8192))
    return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=300))['message']['content'].strip()
def em(p,r): return int(any(nz(p)==nz(a) for a in r['a']+[r['gold'][-1]]))
def f1(p,r):
    b=0
    for a in r['a']+[r['gold'][-1]]:
        x,y=nz(p),nz(a);c=sum(min(x.count(w),y.count(w)) for w in set(x)); b=max(b,2*c/(len(x)+len(y)) if c else 0)
    return b

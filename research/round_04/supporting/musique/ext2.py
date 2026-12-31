import json,re,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from ext import show
def chat(model,u,n):
    d=dict(model=model,messages=[dict(role='user',content=u)],stream=False,think=False,keep_alive='20m',options=dict(num_predict=n,temperature=0,seed=0,num_ctx=2048))
    for z in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=180))['message']['content'].strip()
        except Exception as e: err=e;time.sleep(1+z)
    raise RuntimeError(err)
def ext2(model,r,p):
    o=chat(model,f'''You extract facts that could answer sub-questions. [X] is a placeholder for a name you must fill in from the paragraph.

Example sub-questions:
1. Who founded Acme?
2. Who is the spouse of [X]?
3. In which city was [X] born?
Example paragraph: Joe Kim: Joe Kim (born in Turin) is a chemist. He married Sue Orr in 1990.
Example output:
2 | Joe Kim | Sue Orr
3 | Joe Kim | Turin
(Question 1 is skipped: the paragraph does not say who founded Acme.)

Sub-questions:
{show(r['steps'])}
Paragraph: {p}
Write one line per answer: number | the name replacing [X] | short answer (at most 6 words). For question 1 use - as the name. Skip every sub-question the paragraph does not explicitly answer. If none is answered, write NONE.
Output:''',80)
    E=[]
    for l in o.splitlines():
        z=[t.strip(' .*"') for t in l.split('|')]
        if len(z)==3 and z[0].isdigit() and 1<=int(z[0])<=len(r['steps']) and z[2] and len(z[2].split())<=8 and z[2].lower() not in('none','unknown','-','n/a') and (z[0]=='1' or z[1].lower() not in('x','[x]','-','')): E.append((int(z[0]),z[1],z[2]))
    return E
nz=lambda s:re.sub(r'\b(the|a|an)\b','',re.sub(r'[^\w ]','',s.lower())).split()
def sim(a,b):
    a,b=set(nz(a)),set(nz(b)); return bool(a and b) and (a<=b or b<=a)
def score(r,X):
    G=r['gold'];h=[]
    for k,i in enumerate(r['sup']): h.append(any(e[0]==k+1 and sim(e[2],G[k]) and (k==0 or sim(e[1],G[k-1])) for e in X[i]))
    return h
if __name__=='__main__':
    m=sys.argv[1];D=json.load(open('dev.json'))[:int(sys.argv[2])];t=time.time();H=[];nd=0
    for r in D:   # chỉ đoạn vàng + 3 đoạn nhiễu để dò nhanh
        idx=r['sup']+[i for i in range(20) if i not in r['sup']][:2]
        with ThreadPoolExecutor(2) as ex: Y=dict(zip(idx,ex.map(lambda i:ext2(m,r,r['P'][i]),idx)))
        s=score(r,Y);H.append(s);nd+=sum(len(Y[i]) for i in idx if i not in r['sup'])
        print(s,[(r['gold'][k],Y[i]) for k,i in enumerate(r['sup'])])
    print(m,'bước vàng trích đúng %.2f'%(sum(map(sum,H))/sum(map(len,H))),'chuỗi đủ %d/%d'%(sum(map(all,H)),len(H)),'fact mỗi đoạn nhiễu %.2f'%(nd/2/len(D)),'giây %.0f'%(time.time()-t))

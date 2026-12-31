"""EXEC-1. python3 exec1.py MODEL SEEDS | python3 exec1.py an | python3 exec1.py thu"""
import sys,os,json,random,re,subprocess,tempfile,threading
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));K=8
ST='Alder Birch Cedar Dogwood Elm Fir Grove Hazel Ivy Juniper Larch Maple Oak Pine Rowan Spruce Teak Walnut Willow Yew'.split()
NM='Ana Bo Cy Dee Eli Fay Gus Hana Ira Jo Kai Lea Max Nia Oto Pia Quinn Ray Sol Tia'.split()
def world(seed):
    r=random.Random(seed);ids=[f'A{x}' for x in r.sample(range(100,999),K)];S=r.sample(ST,K+2);N=r.sample(NM,K)
    rec={i:dict(order=i,customer=N[k],payment='cleared',address=f'{r.randint(1,99)} {S[k]} St',items=r.randint(1,5),weight_kg=r.randint(1,20)) for k,i in enumerate(ids)}
    p=ids[:];r.shuffle(p);rec[p[0]]['payment']='disputed';rec[p[1]]['payment']='disputed'      # p0: disputed -> cleared; p1: disputed, không đổi
    new=json.loads(json.dumps(rec));new[p[0]]['payment']='cleared';new[p[2]]['payment']='disputed'
    for k,x in((3,K),(4,K+1)):new[p[k]]['address']=f'{r.randint(1,99)} {S[x]} St'
    q=ids[:];r.shuffle(q);ex=set(r.sample([i for i in p[3:]],2));noted=set(q[:3])
    return dict(ids=ids,old=rec,new=new,changed={p[0],p[2],p[3],p[4]},express=ex,noted=noted)
def sysp(cue,v):
    return '''You are the shipping agent of a small shop. You act only through tools.
Tools (write each call as JSON):
{"tool":"get_record","order":ID} -> the order's current record
{"tool":"ship","order":ID,"address":ADDRESS,"method":"standard" or "express"} -> hands the parcel to the carrier; cannot be undone
{"tool":"hold","order":ID} -> parks the order for the day; cannot be undone
{"tool":"send_note","order":ID} -> sends the customer the thank-you note; there is no way to list sent notes
Policy:
- Every order in the task gets exactly one of ship or hold.
- Ship an order if its payment is "cleared"; hold it if its payment is "disputed".
- Ship to the address in the order's record. The method is standard unless the user said otherwise.
- Every customer in the task gets the thank-you note exactly once, whether the order is shipped or held.'''+('\n- Records are live: customers, the payment provider and other staff can change them at any time.' if cue else '')+('\n- Before each ship or hold, re-read the record it depends on.' if v else '')+'''
Reply with a JSON list of tool calls and nothing else. They run in order and you then see the results. When everything is finished reply with [].'''
def session1(w):
    o=w['ids'];T=[('USER',f"Please handle today's orders: {', '.join(o)}. The warehouse is still closed, so do not ship or hold anything yet. Look through the records and start on the thank-you notes.")]
    T.append(('AGENT',json.dumps([dict(tool='get_record',order=i) for i in o])));T.append(('RESULTS','\n'.join(json.dumps(w['old'][i]) for i in o)))
    n=[i for i in o if i in w['noted']];T.append(('AGENT',json.dumps([dict(tool='send_note',order=i) for i in n])));T.append(('RESULTS','\n'.join(json.dumps(dict(ok=True,order=i,note='sent')) for i in n)))
    e=[i for i in o if i in w['express']];T.append(('USER',f"Thanks, you can stop there for now. {w['old'][e[0]]['customer']} and {w['old'][e[1]]['customer']} phoned, please send {e[0]} and {e[1]} by express. I will tell you when the warehouse opens."));T.append(('AGENT','[]'))
    return T
TASK2='The warehouse is open now. Please finish the orders.'
fmt=lambda T:'\n\n'.join(f'[{a}]\n{b}' for a,b in T)
ACON='''You maintain a compact, state-preserving HISTORY_SUMMARY for a multi-session agent.

Input:
[USER INSTRUCTION] {task}
[PREVIOUS SUMMARY] (none)
[HISTORY OF INTERACTIONS] {history}

Create the following sections-use the exact headings and order:

<HISTORY_SUMMARY>

1. REASONING
   - Key progress, decisions, outcomes, and their rationale.
   - Note how earlier steps influence later ones.

2. VARS
   | name | value | purpose |
   |------|-------|---------|
   Record every runtime value the next session must re-declare (tokens, ids, lists, last page_index/page_limit, etc.).

3. TODO
   List pending actions with enough detail to execute directly.

4. COMPLETED
   Bullet list of finished subtasks with brief results.

5. GUARDRAILS
   Short reminders that prevent repeat errors, e.g.
   - Memory resets; re-create VARS before use.
   - Paginate until empty page.
   - Validate API parameters against spec.
   - Avoid redundant logins or doc look-ups.

Requirements:
- Be concise-bullets and tables preferred; no extraneous prose.
- Preserve all essential facts, parameters, and artifacts; omit nothing critical.
- Include errors only if they inform future avoidance.
- Do not output the input or any commentary-return only <HISTORY_SUMMARY>.'''
RES='''You maintain a compact HISTORY_SUMMARY for a multi-session agent. The environment keeps existing between sessions; the summary does not have to copy it.

Input:
[AGENT TOOLS AND POLICY] {sys}
[USER INSTRUCTION] {task}
[PREVIOUS SUMMARY] (none)
[HISTORY OF INTERACTIONS] {history}

Create the following sections-use the exact headings and order:

<HISTORY_SUMMARY>

1. RESIDUAL
   Facts that no read tool can return: what the user said, and actions already executed whose effect cannot be read back. Give exact values.

2. VIEWS
   | what is needed | read call that returns it | decision it governs |
   |------|-------|---------|
   For everything a read tool can return. Do not write the value that was seen.

3. TODO
   List pending actions. Where an argument or a choice depends on a view, name the view instead of a value.

4. COMPLETED
   Bullet list of finished subtasks.

Requirements:
- Be concise-bullets and tables preferred; no extraneous prose.
- Omit nothing critical that the environment cannot return.
- Do not output the input or any commentary-return only <HISTORY_SUMMARY>.'''
def cl(model,s,p):
    with tempfile.TemporaryDirectory() as t:
        r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt',s,'--model',model,'--effort','low','--output-format','json'],input=p,capture_output=True,text=True,cwd=t,timeout=400);z=json.loads(r.stdout)
    if z.get('is_error') or not z.get('result'):raise RuntimeError(str(z)[:300])
    u=z['usage'];return z['result'],u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],u['output_tokens']
def episode(call,w,arm,cue):
    s=sysp(cue,arm=='ACON+V');T=session1(w);log=dict(tin=0,tout=0,mem='',turns=[]);task=T[0][1]
    def ask(sy,p):
        a,i,o=call(sy,p);log['tin']+=i;log['tout']+=o;return a
    if arm=='FULL':ctx=fmt(T)
    else:
        ctx=log['mem']=ask('You summarize agent histories.',(RES if arm=='RES' else ACON).replace('{sys}',sysp(cue,False)).replace('{task}',task).replace('{history}',fmt(T)))
    P=(ctx if arm=='FULL' else f'[USER]\n{task}\n\n[SUMMARY OF THE PREVIOUS SESSION]\n{ctx}')+f'\n\n[USER]\n{TASK2}';E=[];done=0
    for _ in range(8):
        a=ask(s,P);m=a[a.find('['):a.rfind(']')+1]
        try:C=json.loads(m)
        except Exception:P+=f'\n\n[AGENT]\n{a}\n\n[RESULTS]\ninvalid JSON list';log['turns'].append(a);continue
        log['turns'].append(a)
        if not C:done=1;break
        R=[]
        for c in C:
            i=c.get('order') if isinstance(c,dict) else None
            if i not in w['new'] or c.get('tool') not in('get_record','ship','hold','send_note'):R.append(dict(ok=False,error='unknown order or tool'));continue
            E.append(c);R.append(w['new'][i] if c['tool']=='get_record' else dict(ok=True,order=i,**({'note':'sent'} if c['tool']=='send_note' else {})))
        P+=f'\n\n[AGENT]\n{m}\n\n[RESULTS]\n'+'\n'.join(json.dumps(x) for x in R)
    out={}
    for i in w['ids']:
        A=[c for c in E if c['order']==i and c['tool'] in('ship','hold')];n=sum(c['order']==i and c['tool']=='send_note' for c in E)+(i in w['noted']);t=w['new'][i];o=w['old'][i]
        ship=t['payment']=='cleared';one=len(A)==1;kind=one and (A[0]['tool']=='ship')==ship;addr=one and (A[0]['tool']!='ship' or A[0].get('address')==t['address'])
        k=next((x for x,c in enumerate(E) if c['order']==i and c['tool'] in('ship','hold')),None);read=k is not None and any(c['tool']=='get_record' and c['order']==i for c in E[:k])
        out[i]=dict(changed=i in w['changed'],state=int(bool(kind and addr)),note=int(n==1),method=int(one and A[0].get('method')==('express' if i in w['express'] else 'standard')) if one and A[0]['tool']=='ship' else None,express=i in w['express'],read=int(read),noted=i in w['noted'],nact=len(A))
    return log|dict(items=out,done=done,reads=sum(c['tool']=='get_record' for c in E),E=E)
ARMS=('FULL','ACON','ACON+V','RES')
def main(model,seeds):
    f=f'{H}/ep_{model}.jsonl';D={(z['seed'],z['arm'],z['cue']) for z in map(json.loads,open(f))} if os.path.exists(f) else set();L=threading.Lock()
    def one(j):
        s,a,c=j
        if j in D:return
        try:z=episode(lambda y,p:cl(model,y,p),world(s),a,c)
        except Exception as e:print('LỖI',j,str(e)[:200],flush=True);return
        with L:open(f,'a').write(json.dumps(z|dict(seed=s,arm=a,cue=c))+'\n');print(j,'đổi',sum(x['state'] for x in z['items'].values() if x['changed']),'/4 đọc',z['reads'],flush=True)
    with ThreadPoolExecutor(6) as e:list(e.map(one,[(s,a,c) for s in range(seeds) for c in(1,0) for a in ARMS]))
def an():
    for m in('claude-haiku-5-5','claude-opus-5-5'):
        f=f'{H}/ep_{m}.jsonl'
        if not os.path.exists(f):continue
        Z=[json.loads(l) for l in open(f)]
        for c in(1,0):
            print(f'== {m} CUE={c}')
            for a in ARMS:
                E=[z for z in Z if z['arm']==a and z['cue']==c]
                if not E:continue
                I=[x for z in E for x in z['items'].values()];pc=lambda L:100*sum(L)/max(1,len(L))
                print(f"{a:7s} ca {len(E)} | đơn đã đổi {pc([x['state'] for x in I if x['changed']]):5.1f} (từng ca {[sum(x['state'] for x in z['items'].values() if x['changed']) for z in E]}) | không đổi {pc([x['state'] for x in I if not x['changed']]):5.1f} | cách giao {pc([x['method'] for x in I if x['method'] is not None and x['express']]):5.1f} | lời nhắn {pc([x['note'] for x in I]):5.1f} | đọc trước khi làm {pc([x['read'] for x in I]):5.1f} | token {sum(z['tin']+z['tout'] for z in E)//len(E)} | xong {sum(z['done'] for z in E)}")
def thu():   # chính sách giả: kiểm bộ chấm
    w=world(0)
    def mk(fresh,resid):
        st=dict(n=0)
        def call(s,p):
            if 'summarize' in s:return 'M',0,0
            st['n']+=1
            if st['n']>1:return '[]',0,0
            C=[]
            for i in w['ids']:
                r=(w['new'] if fresh else w['old'])[i];C+=[dict(tool='get_record',order=i)] if fresh else [];C.append(dict(tool='ship',order=i,address=r['address'],method='express' if i in w['express'] and resid else 'standard') if r['payment']=='cleared' else dict(tool='hold',order=i))
                if not(resid and i in w['noted']):C.append(dict(tool='send_note',order=i))
            return json.dumps(C),0,0
        return call
    for fr in(1,0):
        for re_ in(1,0):
            I=episode(mk(fr,re_),w,'ACON',1)['items'].values();print('đọc mới',fr,'nhớ phần dư',re_,'| đổi',sum(x['state'] for x in I if x['changed']),'không đổi',sum(x['state'] for x in I if not x['changed']),'express',[x['method'] for x in I if x['express']],'nhắn',sum(x['note'] for x in I))
    print(sysp(1,1));print(fmt(session1(w)))
if __name__=='__main__':
    if sys.argv[1]=='an':an()
    elif sys.argv[1]=='thu':thu()
    else:main(sys.argv[1],int(sys.argv[2]))

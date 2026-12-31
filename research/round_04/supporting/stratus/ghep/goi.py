"""LLM khai thư viện có lỗ; phản hồi = tập quan sát xung đột tối thiểu. Cùng dữ liệu, model, effort, số vòng như PROG.
python3 ghep/goi.py tv FILE A B   |  python3 ghep/goi.py ct FILE A B K   (ct: K chương trình trọn vẹn, đối thủ)"""
import sys,os,json,re,ast,subprocess,tempfile,threading
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import exec8 as X,exec9 as X9,exec13 as E,exec15 as M
from concurrent.futures import ThreadPoolExecutor
H_=os.path.dirname(os.path.abspath(__file__));MAY=open(H_+'/may.py').read()
SYS=X.CTX+'''Do not commit to one program. Describe a SPACE of programs for each party; an exact solver will keep every member of the space that reproduces the log, and will repair the database only where the surviving members agree. A member that is missing from your space can never be recovered, and a needless one is removed by the data, so include business conditions that the log does not contradict, even if you are not sure they exist.
Reply with one ```python block, no imports, no I/O, defining for each party P in shop, repricer, reorder:
SPACE = {"shop": {"hole_name": [possible values], ...}, "repricer": {...}, "reorder": {...}}
def P_units(state, event): return a list of flat dicts of plain values, one per independent decision the party makes for this event (for example one per row it considers). Each dict x holds everything the rule may read.
def P_rule(x, h): return the list of writes [table, row id, field, value] for that decision ([] if none).
state[table][row id][field] gives values just before the event; event has "id", "writer", "input". Do not modify state.
h.hole_name gives the value of a hole. Use holes for on/off switches (0/1), for choices between alternative forms or orders of evaluation, and for constants (list(range(a,b)) wide enough to be safe, up to a few hundred values). Read a hole only where it matters (put the switch test first). Comparisons, + - * // % / and max/min work on holes. Never use a hole in P_units.
User and agent events are applied verbatim by the harness.'''
def box(jobs,gio=170,ham='chay'):
    S='import json,sys\n'+MAY.split("if __name__=='__main__'")[0]+'\nHAM='+ham+'\nJ=json.load(sys.stdin);print(json.dumps([HAM(j) for j in J]))'
    r=subprocess.run(['sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(deny process-fork)',sys.executable,'-I','-c',S],input=json.dumps(jobs),capture_output=True,text=True,cwd=tempfile.gettempdir(),timeout=gio)
    if r.returncode:raise ValueError(r.stderr[-300:])
    return json.loads(r.stdout)
def an_toan(code):
    for n in ast.walk(ast.parse(code)):
        if isinstance(n,(ast.Import,ast.ImportFrom)) or isinstance(n,ast.Attribute) and n.attr.startswith('_') or isinstance(n,ast.Name) and n.id in('open','exec','eval','compile','__import__','input','globals','getattr','setattr','vars'):raise ValueError('forbidden code')
def tv(w,rounds=3):
    p=X.data(w);L=dict(tin=0,tout=0,turns=[],info=[]);best=None
    for k in range(rounds):
        a,i,o=X9.cl('claude-opus-5-5','low',SYS,p);L['tin']+=i;L['tout']+=o;L['turns'].append(a);fb=None
        try:
            c=re.findall(r'```python\n(.*?)```',a,re.S)[-1];an_toan(c);r=box([dict(code=c,logs=[[w['s0'],w['E']]])])[0]['info']
        except Exception as e:L['info'].append(repr(e)[:300]);fb='failed: '+repr(e)[:300]
        else:
            L['info'].append(r);ok=sum(r[w_].get('hop',0)>0 for w_ in r)
            if best is None or ok>best[0]:best=(ok,c)
            if ok==3:break
            fb=''
            for w_,z in r.items():
                if z.get('hop'):continue
                fb+=f'\n{w_}: '+(f"error {z['loi']}" if 'loi' in z else 'too many surviving combinations to track; make the space more compact' if 'tran' in z else 'logged writes that no member can produce: '+json.dumps(z['thua']) if z.get('thua') else 'no member of your space reproduces these logged decisions together, as [log, event id, x, logged writes]; a form of rule is missing or a range is too narrow:\n'+'\n'.join(map(json.dumps,z['xd'][:10])))
        p+=f'\n\n[YOUR CODE]\n{a}\n\n[HARNESS]\n{fb}\nSend corrected full code for all parties.'
    return L|dict(code=best and best[1],ok=best[0] if best else 0)
def main(kind,fn,A,B,K=1):
    F=H_+'/'+fn;D={(z['seed'],z['k']) for z in map(json.loads,open(F))} if os.path.exists(F) else set();lk=threading.Lock();X.cl=X9.cl
    def one(q):
        s,k=q
        if q in D:return
        w=json.loads(json.dumps(E.nw(M.rules(s)[0],s)))
        for _ in range(2):
            try:z=tv(w) if kind=='tv' else (lambda r:X.score(w,r[0])|r[1])(X.prog(w,3));break
            except Exception as e:print('LỖI',q,repr(e)[:200],flush=True)
        else:return
        with lk:open(F,'a').write(json.dumps(z|dict(seed=s,k=k))+'\n')
    with ThreadPoolExecutor(6) as e:list(e.map(one,[(s,k) for s in range(int(A),int(B)) for k in range(int(K))]))
if __name__=='__main__':main(*sys.argv[1:])

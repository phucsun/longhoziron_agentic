"""SUP-1: model mạnh và model local trên cùng mẫu, cùng lời nhắc, phiên cô lập, mỗi mẫu một lượt gọi độc lập.
python3 run_strong.py BACKEND SET   BACKEND: claude | codex | qwen3.5:4b | gemma3:4b | gemma3:12b   SET: A | C
Điều kiện: ans  = xem đáp án dự kiến trước rồi mới tới mảnh · evi = chỉ mảnh, không đáp án · dec = tách câu hỏi trước (chưa thấy mảnh), rồi điền từng bước
Cơ chế đề xuất 'code' = mã đối chiếu giá trị với câu trích trên đúng đầu ra của dec, không gọi thêm model.
Phiên con không có công cụ, thư mục trống, không CLAUDE.md/bộ nhớ. Lượt Codex nào gọi công cụ thì đánh dấu tool=1 và loại."""
import sys,json,re,os,subprocess,tempfile,time,threading,urllib.request
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
SYS="You answer the user's request using only the text given."
SCH='Then give JSON only, with no other text: {"sufficient": true or false, "p_sufficient": number from 0 to 1, "answer": "shortest answer the evidence best supports, or null", "missing": "the single fact that is missing, or null"%s}'
DEF='Evidence is sufficient only if the quotes together state every fact needed to get from the question to its answer, about the right entities. Do not use outside knowledge to fill a gap.'
ev=lambda x:'\n'.join(f'{i}. {f}' for i,f in enumerate(x['frag'],1)) or '(none)'
def p_ans(x):return f"Check a proposed answer.\n\n# Question\n{x['q']}\n\n# Proposed answer\n{x['cand']}\n\n# Evidence\n{ev(x)}\n\n{DEF}\n"+SCH%', "proposed_answer_supported": true or false'
def p_evi(x):return f"Judge whether the evidence is enough to answer the question.\n\n# Question\n{x['q']}\n\n# Evidence\n{ev(x)}\n\n{DEF}\n"+SCH%''
def p_plan(x):return f"Split the question into the shortest chain of simple look-ups. Each step asks for exactly one fact about one entity. Do not answer anything.\n\n# Question\n{x['q']}\n\n"+'Give JSON only, with no other text: a list of 1 to 5 strings, in the order they must be looked up. Refer to the answer of step 1 as #1, of step 2 as #2, and so on. The last step must give the answer to the question.\n\nExample question: In what year was the university attended by the author of The Glass Harbor founded?\nExample output: ["Who is the author of The Glass Harbor?", "Which university did #1 attend?", "In what year was #2 founded?"]'
def p_fill(x,P):return f"For each step, find the evidence item that states its answer.\n\n# Question\n{x['q']}\n\n# Steps\n"+'\n'.join(f'{i}. {s}' for i,s in enumerate(P,1))+f"\n\n# Evidence\n{ev(x)}\n\n{DEF} An item about a different entity or a different relation does not count.\n"+(SCH%', "steps": [{"step": 1, "value": "shortest answer stated by the item, or null", "item": number of the item or null}]')
NP=900;USE=[];LK=threading.Lock()
def claude(p):
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run(['claude','-p','--safe-mode','--tools','','--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--system-prompt',SYS,'--model','claude-opus-5-5','--effort','low','--output-format','json'],input=p,capture_output=True,text=True,cwd=d,timeout=240)
    z=json.loads(r.stdout)
    if z.get('is_error') or not z.get('result'):raise RuntimeError(str(z)[:300])
    u=z['usage'];return dict(text=z['result'],tin=u['input_tokens']+u['cache_creation_input_tokens']+u['cache_read_input_tokens'],tout=u['output_tokens'],tool=0,model=sorted(z['modelUsage']))
OFF=[y for f in 'apps browser_annotation_api browser_use browser_use_external browser_use_full_cdp_access code_mode_host collaboration_modes computer_use goals hooks image_generation in_app_browser multi_agent plugins remote_plugin shell_tool skill_mcp_dependency_install tool_suggest unified_exec workspace_dependencies'.split() for y in('--disable',f)]
def codex(p):
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run(['codex','exec','--sandbox','read-only','--ephemeral','--ignore-user-config','--ignore-rules','--skip-git-repo-check',*OFF,'-c','web_search="disabled"','-c','model_reasoning_effort="low"','-C',d,'--json','-'],input=SYS+'\n\n'+p,capture_output=True,text=True,timeout=240)
    E=[json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')];M=[e['item']['text'] for e in E if e['type']=='item.completed' and e['item'].get('type')=='agent_message'];u=next((e['usage'] for e in E if e['type']=='turn.completed'),None)
    if not M or not u:raise RuntimeError((r.stdout[-300:]+r.stderr[-300:]))
    return dict(text=M[-1],tin=u['input_tokens'],tout=u['output_tokens'],tool=int(any(e.get('item',{}).get('type') not in(None,'agent_message','reasoning','error') for e in E)),model='mặc định của codex-cli')
def local(m):
    def f(p):
        q=dict(model=m,messages=[dict(role='system',content=SYS),dict(role='user',content=p)],stream=False,options=dict(temperature=0,seed=0,num_predict=NP,num_ctx=8192))
        if m.startswith('qwen'):q['think']=False
        z=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',json.dumps(q).encode()),timeout=900));return dict(text=z['message']['content'],tin=z.get('prompt_eval_count'),tout=z.get('eval_count'),tool=0,model=m)
    return f
def js(t,k='{'):
    a,b=(t.find('{'),t.rfind('}')) if k=='{' else (t.find('['),t.rfind(']'))
    try:return json.loads(t[a:b+1])
    except Exception:return None
def main(B,S):
    X=json.load(open(f'{H}/set{S}.json'));out=f"{H}/raw_{B.replace(':','_')}_{S}.jsonl";C={}
    if os.path.exists(out):
        for l in open(out):z=json.loads(l);C[z['key']]=z
    f={'claude':claude,'codex':codex}.get(B) or local(B);g=open(out,'a');stop=threading.Event()
    def ask(key,p):
        if key in C:return C[key]
        for k in range(2):
            if stop.is_set():return None
            try:
                t=time.time();z=f(p)|dict(key=key,prompt=p,sec=round(time.time()-t,1))
                with LK:C[key]=z;g.write(json.dumps(z,ensure_ascii=False)+'\n');g.flush()
                return z
            except Exception as e:
                m=str(e);print(key,m[:200],flush=True)
                if re.search('limit|quota|429|usage',m,re.I):stop.set();return None   # chạm hạn mức thì dừng hẳn, không thử lách
        return None
    qs={x['id'].split('|')[0]:x for x in X}
    with ThreadPoolExecutor(4 if B in('claude','codex') else 1) as ex:
        P={i:ex.submit(ask,f'{i}|plan',p_plan(x)) for i,x in qs.items()};P={i:js(v.result()['text'],'[') if v.result() and not v.result()['tool'] else None for i,v in P.items()};J=[]
        for x in X:
            J+=[ex.submit(ask,x['id']+'|ans',p_ans(x)),ex.submit(ask,x['id']+'|evi',p_evi(x))];pl=P[x['id'].split('|')[0]]
            if isinstance(pl,list) and pl:J.append(ex.submit(ask,x['id']+'|fill',p_fill(x,[str(s) for s in pl])))
        [j.result() for j in J]
    print(B,S,'lượt',len(C),'token vào',sum(z['tin'] or 0 for z in C.values()),'ra',sum(z['tout'] or 0 for z in C.values()),'có gọi công cụ',sum(z['tool'] for z in C.values()),'dừng vì hạn mức' if stop.is_set() else 'đủ')
if __name__=='__main__':main(*sys.argv[1:3])

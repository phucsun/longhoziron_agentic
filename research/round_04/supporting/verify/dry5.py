"""Chạy khô 8 nhánh trên diag bằng model giả tất định (kiểm ống dẫn, KHÔNG phải kết quả)."""
import sys,json,re,hashlib;sys.path[:0]=['../actions'];import loop as L
S,LO,HI=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def llm(p,mx):
    h=int(hashlib.sha256(p.encode()).hexdigest(),16)
    if '# Proposed answer' in p:t='[{"need":"who is it","value":"London","fragment":1,"against":null},{"need":"where was the person born","value":"","fragment":null}]' if h%20 else 'rác'
    elif '# Evidence' in p:t='<answer>London</answer>'
    elif 'query_agents' in p and '## Question\n\n' in p:t='<answer>'+('Paris' if h%3 else 'London')+'</answer>' if p.count('<tool_response>')>=1+h%4 else '<tool_call>\n<function=query_agents>\n<parameter=query>\n'+re.search(r'## Question\n\n(.{0,60})',p)[1]+'\n</parameter>\n</function>\n</tool_call>'
    else:q=re.findall(r'Paragraph \d+: [^\n]*\n?([^\n]{40,160})',p);t=json.dumps(dict(evidence=q[h%len(q)],answer='London')) if q and h%5==0 else 'Unknown'
    return [t,len(p)//4,9,'stop']
import io,contextlib
for a,o in [(a,'dev1_'+a) for a in('B1F','T5','T5-check','T5-ans','T5-link')]+[(a,'dev2_'+a) for a in('T5-src','T5-ent','T5-last','T5-orac')]:
    with contextlib.redirect_stdout(io.StringIO()):L.main(a,'../parser_pilot/data/musique16k_diag.json',f'{S}/{o}_{LO}',LO,HI,llm=llm)

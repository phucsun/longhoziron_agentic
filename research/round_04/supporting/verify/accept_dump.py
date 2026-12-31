import json,re,sys
r=lambda *F:{(p:=l.strip().split('|'))[1]:p for f in F for l in open('../actions/'+f) if l.count('|')>=4}
A,B=r('labels_claude.txt','labels20_claude.txt'),r('labels_codex.txt','labels20_codex.txt');bad={'EVA','COR'};sh=lambda s,n:re.sub(r'\s+',' ',str(s))[:n]
E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};out=[];n=0
for i,e in E.items():
    if i not in A or e['A']['strict'] or e['A']['status']!='answered' or A[i][3] in bad and B[i][3] in bad:continue
    n+=1;t=e['A']['trace'];last=t[t.rfind('</tool_call>')+12:]
    out.append(f"## {n}. {i} [{A[i][3]}/{B[i][3]}] {len(e['A']['rounds'])} vòng\nHỏi: {e['q']}\nVàng: {e['gold'][:3]}\nMảnh: "+' ‖ '.join(dict.fromkeys(sh(d.get('evidence') or d.get('raw_response'),260)+' → '+sh(d.get('answer'),70) for x in e['A']['rounds'] for d in x['found'].values()))[:1500]+f"\nLead trước khi nhận: {sh(last,1500)}\nĐoạn vàng: "+' ‖ '.join(sh(g,330) for g in e['gp'])+'\n')
open('accept.md','w').write('\n'.join(out));print('\n'.join(out))

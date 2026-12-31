"""Hồ sơ các câu PARSER (A) sai, G đúng (100 câu đầu, chốt)."""
from common import *
E=[json.loads(l) for l in open(P+'/e2.jsonl')][:100];O=[]
for e in E:
    if e['A']['sub_em'] or not e['G']['sub_em']: continue
    s=f"\n## {e['id']}\nCâu hỏi: {e['q']}\nVàng: {e['gold']}\nPARSER trả lời: {e['A'].get('pred')} (đúng={bool(e['A']['sub_em'])}) | F: {e['F'].get('pred')} | G: {e['G'].get('pred')}\nĐoạn vàng:\n"+'\n'.join('- '+p[:650].replace('\n',' :: ') for p in e['gp'])+'\nDiễn biến:\n'
    for k,r in enumerate(e['A']['rounds'],1):
        s+=f"{k}. q: {r['q']}\n"+''.join(f"   chunk {i} [{'BỊ LOẠI' if re.search('[uU]nknown',t) else 'tới lead'}]: {t[:420]}\n".replace('\n   ','\n').replace('```','') for i,t in enumerate(r['raw']) if not re.match(r'\W*unknown\W*$',t.strip(),re.I))
    O.append(s)
open('decomp_cases.md','w').write(f'# {len(O)} câu PARSER (A) sai, G đúng trong 100 câu đầu E2\n'+''.join(O));print(len(O),sum(map(len,O)))

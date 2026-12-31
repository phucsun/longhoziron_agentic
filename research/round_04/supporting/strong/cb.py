"""Đối chứng trí nhớ: cùng câu hỏi, không văn bản. Và chấm lại nới (bỏ markdown, bỏ phần trong ngoặc) áp như nhau cho mọi nhánh; in đủ để đọc tay."""
import json,re,sys,os;sys.argv=['x','claude','0'];import jr1 as X
from concurrent.futures import ThreadPoolExecutor
Z=json.load(open('jr1_claude.json'));D={r['id']:r for r in X.U.D};cl=lambda s:re.sub(r'\([^)]*\)?','',s.replace('*','')).split(';')[0].strip()
def g(z):return X.f(f"Question: {D[z['id']]['input']}\n\nAnswer from memory with the shortest possible answer. Write NONE only if you have no idea.\nAnswer:",dict(tin=0,tout=0,calls=0)).split('\n')[0]
with ThreadPoolExecutor(4) as e:B=list(e.map(g,Z))
A=['CB','FULL','SEQ','OPEN','OPENL','FWD','TWO'];S={a:0 for a in A}
for z,b in zip(Z,B):
    z['CB']=dict(a=b);print('\n#',z['id'][:22],D[z['id']]['input'],'| VÀNG',z['G'],z['gold'])
    for a in A:o=int(X.ok(cl(z[a]['a']),z['G']));S[a]+=o;print('  ',a,o,z[a]['a'][:110])
    print('   chỗ đứt',[(c['i'],c['v'][:30],c['gold'],c['has']) for c in z['TWO']['cuts']])
print(S);json.dump(Z,open('jr1_claude_cb.json','w'),ensure_ascii=False,indent=1)

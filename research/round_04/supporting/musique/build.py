import json,glob,random,re
R={}
for f in glob.glob('/private/tmp/claude-501/s/857008143190/scratchpad/r4/musique/r*.json'):
    for x in json.load(open(f))['rows']: R[x['row']['id']]=x['row']
O=[]
for r in R.values():
    if r['id'].split('__')[0] not in('3hop1','4hop1'): continue
    D=r['question_decomposition'];i=[d['paragraph_support_idx'] for d in D];n=len(i)
    if any(max(i[k],i[k+1])<i[0] for k in range(1,n-1)): O.append(dict(id=r['id'],q=r['question'],a=[r['answer']]+list(r['answer_aliases']),steps=[d['question'] for d in D],gold=[d['answer'] for d in D],sup=i,P=[p['title']+': '+p['paragraph_text'] for p in sorted(r['paragraphs'],key=lambda p:p['idx'])]))
O.sort(key=lambda r:r['id']);random.Random(4).shuffle(O)
json.dump(O[:100],open('test.json','w'));json.dump(O[100:112],open('dev.json','w'));json.dump(O[112:],open('rest.json','w'));print(len(O),sum(len(' '.join(o['P']).split()) for o in O)/len(O))

# Chạy trên Mac: dựng MuSiQue 3-4 bước (chuỗi thẳng) kéo dài ~112K token. Không trùng 273 câu đã dùng trước.
import json,glob,random,sys
SRC=sys.argv[1];MAXC=int(sys.argv[2]) if len(sys.argv)>2 else 430000;TAG=sys.argv[3] if len(sys.argv)>3 else '';old={r['id'] for f in('test','dev','rest') for r in json.load(open(f'../musique/{f}.json'))}
R={}
for f in glob.glob(SRC+'/r*.json'):
    for x in json.load(open(f))['rows']:R[x['row']['id']]=x['row']
txt=lambda p:(p['title'],p['paragraph_text'].strip())
pool=sorted({txt(p) for r in R.values() for p in r['paragraphs']})
Q=sorted((r for r in R.values() if r['id'].split('__')[0] in('3hop1','4hop1') and r['id'] not in old),key=lambda r:r['id'])
random.Random(2026).shuffle(Q)
def make(r,n=800,maxchar=MAXC):
    g=random.Random(r['id']);own=[txt(p) for p in sorted(r['paragraphs'],key=lambda p:p['idx'])];D=r['question_decomposition']
    P=list(dict.fromkeys(own));L=sum(map(lambda p:len(p[1]),P));seen=set(P)
    while L<maxchar and len(P)<4*n:
        p=pool[g.randrange(len(pool))]
        if p not in seen:seen.add(p);P.append(p);L+=len(p[1])
    g.shuffle(P);at={p:i+1 for i,p in enumerate(P)}
    return dict(id=r['id'],input=r['question'],answers=[r['answer'],*r['answer_aliases']],context='\n\n'.join(f'Document {i}:\n{t}\n{b}' for i,(t,b) in enumerate(P,1)),
      hops=[dict(q=d['question'],a=d['answer'],doc=at[own[d['paragraph_support_idx']]],text=own[d['paragraph_support_idx']][1]) for d in D])
for name,a,b in(('diag',0,100),('test',100,500),('dev',500,510)):
    O=[make(r) for r in Q[a:b]];json.dump(O,open(f'data/musique{TAG}_{name}.json','w'),ensure_ascii=False)
    print(name,len(O),'ký tự TB',sum(len(o['context']) for o in O)//max(1,len(O)))

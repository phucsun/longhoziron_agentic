import json,math,random,urllib.request
MODEL='gemma3:4b'
def call(prompt,n,temp,seed=0,stop=None):
    d=dict(model=MODEL,prompt=prompt,raw=True,stream=False,logprobs=True,top_logprobs=20,keep_alive='30m',options=dict(num_predict=n,temperature=temp,seed=seed,num_ctx=2048,top_k=0,top_p=1.0,min_p=0.0,repeat_penalty=1.0,stop=stop or ['<end_of_turn>']))
    import time
    for z in range(5):
      try: return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=180))
      except Exception as e:
        time.sleep(1+z)
    raise RuntimeError('ollama')
def chat(u): return f'<start_of_turn>user\n{u}<end_of_turn>\n<start_of_turn>model\n'
FREE='Rewrite the memory in at most 25 words so that the question can be answered later. Output only the new memory.'
SLOT='People or firms in the question may be linked to the memory only by later parts, so keep facts that could matter. Rewrite the memory as at most 3 facts, each in the form "subject|relation|object", separated by "; ". Output only the new memory.'
def mem_prompt(q,m,c,fmt): return chat(f'You read a document in parts and keep a short memory.\nQuestion: {q}\nCurrent memory: {m or "(empty)"}\nNew part: {c}\n{FREE if fmt=="free" else SLOT}')
def ans_prompt(q,m): return chat(f'Memory: {m}\nQuestion: {q}\nAnswer with the city name only.')
N='Tom Mira Leo Anna Paul Nina Carl Rosa Hugo Elsa Ivan Clara Omar Lucy Finn Dora Karl Vera Noel Iris'.split()
C='Oslo Lima Cairo Paris Quito Delhi Rome Tokyo Dublin Vienna'.split(); F='Zentra Kolvex Brimar Dulcor Fenwix'.split()
def inst(seed,K=3):
    r=random.Random(seed); n=r.sample(N,14); c=r.choices(C,k=6); f=r.sample(F,3)
    # three chains firm->founder->spouse->city ; order reversed (city first), so relevance is unknown early
    ch=[(f[i],n[2*i],n[2*i+1],c[i]) for i in range(3)]
    P=[[] for _ in range(K)]
    for (a,b,s,t) in ch:
        P[0].append(f'{s} was born in {t}.'); P[1].append(f'{b} is married to {s}.'); P[2].append(f'{a} was founded by {b}.')
    j=6
    for k in range(K):
        for _ in range(2): P[k].append(f'{n[j]} works with {n[(j+3)%14]}.'); j=6+(j-5)%8
        r.shuffle(P[k])
    a,b,s,t=ch[r.randrange(3)]
    return dict(q=f'In which city was the spouse of the founder of {a} born?',a=t,chunks=[' '.join(p) for p in P])

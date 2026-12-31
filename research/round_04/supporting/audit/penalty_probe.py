"""presence_penalty mặc định của Ollama có tác dụng ở temperature 0 không? So: cache E2 (không truyền) / truyền 1,5 / truyền 0 / không truyền gọi mới."""
import io,contextlib,os,random,urllib.request
with contextlib.redirect_stdout(io.StringIO()): exec(open('replay_e2.py').read())
P=[]
def gen(p,mx,warm=None): r=g0(p,mx,None);P.append((p,mx,r[0]));return r
e2.gen=gen
for e in random.Random(11).sample(E[:140],12): e2.parser(D[e['id']])
R=random.Random(5);S=R.sample([x for x in P if x[1]==512 and 'nknown' not in x[2]],8);L=R.sample([x for x in P if x[1]==2048],3)
def call(p,mx,**o):
    b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>'],**o))).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=300))['response']
c=Counter();out=[]
for nm,X in(('reader',S),('lead',L)):
    for p,mx,old in X:
        a,b,z=call(p,mx),call(p,mx,presence_penalty=1.5),call(p,mx,presence_penalty=0)
        c[nm,'n']+=1;c[nm,'gọi mới = cache']+=a==old;c[nm,'truyền 1.5 = cache']+=b==old;c[nm,'truyền 0 = cache']+=z==old;out.append(dict(kind=nm,cache=old,new=a,pp15=b,pp0=z))
        if nm=='reader' and z!=old: print('CACHE:',old[:260].replace('\n',' '),'\nPP=0 :',z[:260].replace('\n',' '),'\n')
json.dump(out,open(os.path.join(H,'penalty_probe.json'),'w'),ensure_ascii=False,indent=1);print(dict(c))

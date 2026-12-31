import json,re,sys,time
sys.path.insert(0,'../pilot_plan')
from cbe import call
from concurrent.futures import ThreadPoolExecutor
def show(steps):
    o=[]
    for k,s in enumerate(steps):
        s=re.sub(r'#\d','[X]',s); 
        if '>>' in s: a,b=s.split('>>');s=f'What is the "{b.strip()}" of {a.strip()}?'
        o.append(f'{k+1}. {s}')
    return '\n'.join(o)
def ext(r,p):
    o=call(f'''Questions ([X] is an unknown name):
{show(r['steps'])}

Paragraph: {p}

Which of these questions does the paragraph answer, for some name X? For each one, write a line: number | X | answer. Copy X and the answer briefly from the paragraph. For question 1 write "-" as X. If the paragraph answers none, write NONE. Output only the lines.''',90)
    E=[]
    for l in o.splitlines():
        z=[t.strip(' .*"') for t in l.split('|')]
        if len(z)==3 and z[0].isdigit() and 1<=int(z[0])<=len(r['steps']) and z[2] and z[2].lower() not in('none','unknown','-','n/a'): E.append((int(z[0]),z[1],z[2]))
    return E
if __name__=='__main__':
    D=json.load(open(sys.argv[1]));t=time.time()
    with ThreadPoolExecutor(2) as ex,open(sys.argv[2],'w') as g:
        for r in D[:int(sys.argv[3])]:
            X=list(ex.map(lambda p:ext(r,p),r['P']));g.write(json.dumps(dict(id=r['id'],ext=X))+'\n');g.flush();print(r['id'],round(time.time()-t),flush=True)

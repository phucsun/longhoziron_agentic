# gemma3:4b tự ghi memory: cùng 8 câu, cùng 4 lượt x 5 đoạn, cùng <= 400 ký tự.
import json,sys
sys.path.insert(0,'../musique')
from ext2 import chat
from ext import show
import urllib.request
D=json.load(open('../musique/rest.json'))[40:48];O=[]
for r in D:
    m=''
    for t in range(4):
        u=f"You read a document in 4 parts and keep short notes (at most 400 characters). Earlier parts cannot be reread.\nSub-questions; [X] is the answer to the previous one:\n{show(r['steps'])}\n\nCurrent notes:\n{m or '(empty)'}\n\nNew part:\n"+'\n'.join(r['P'][5*t:5*t+5])+"\n\nUpdate the notes: keep facts that answer a sub-question or may link to a name found later, written as \"(number) X -> answer\". Use only the text. Output only the notes, at most 400 characters."
        d=dict(model='gemma3:4b',messages=[dict(role='user',content=u)],stream=False,keep_alive='20m',options=dict(num_predict=170,temperature=0,num_ctx=2048))
        m=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=600))['message']['content'].strip()[:400]
    O.append(m);json.dump(O,open('gemma_m4.json','w'));print(len(O),flush=True)

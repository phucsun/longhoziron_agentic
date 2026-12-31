"""Phát lại E2 CHỈ từ cache (không gọi mô hình), trên bản sao trong thư mục tạm. Kiểm: trace ghi lại có tái tạo đúng không; prompt thật dài bao nhiêu token; có gì bị cắt không."""
import json,os,sys,tempfile,shutil,re
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__));PP=os.path.join(H,'..','parser_pilot');T=tempfile.mkdtemp();os.makedirs(T+'/data')
for f in('hqa_100.json','2wiki_100.json','hotpot_dev.json','cache2.jsonl'): shutil.copy(f'{PP}/data/{f}',T+'/data/'+f)
lines=open(T+'/data/cache2.jsonl').read().split('\n');open(T+'/data/cache2.jsonl','w').write('\n'.join(l for l in lines[:-1])+'\n')
shutil.copy(PP+'/e2.jsonl',T);sys.path.insert(0,PP);os.chdir(T);import e2
def no(*a): raise LookupError('không có trong cache')
e2.raw=no;log=[];g0=e2.gen
def gen(p,mx,warm=None): r=g0(p,mx,None);log.append((mx,len(p),r[1],r[2],r[3]));return r
e2.gen=gen;D={r['id']:r for r in e2.load()};print('nạp',len(D),'câu; câu không có đoạn vàng:',[i for i,r in D.items() if not r['g']],'; số đoạn vàng',Counter(len(r['g']) for r in D.values()))
E=[json.loads(l) for l in open('e2.jsonl')];same=miss=0;bad=[];top=0;cap=0
for e in E:
    log.clear()
    try: A=e2.parser(D[e['id']])
    except LookupError: miss+=1;continue
    A|=e2.sc(A['pred'],D[e['id']]['a'])
    if json.loads(json.dumps(A))=={k:v for k,v in e['A'].items()}: same+=1
    else: bad.append(e['id'])
    for l in log: ALL=globals().setdefault('ALL',[]);ALL.append(l)
print('câu',len(E),'| tái tạo giống hệt',same,'| khác',bad,'| thiếu cache',miss)
sub=[l for l in ALL if l[0]==512];lead=[l for l in ALL if l[0]==2048]
print('agent đọc: prompt token max',max(l[2] for l in sub),'TB',sum(l[2] for l in sub)//len(sub),'| ký tự/token',round(sum(l[1] for l in sub)/sum(l[2] for l in sub),2),'| hết 512 token',sum(l[4]=='length' for l in sub),'/',len(sub))
print('lead: prompt+sinh max',max(l[2]+l[3] for l in lead),'(trần 16384) | ký tự/token nhỏ nhất',round(min(l[1]/l[2] for l in lead),2),'| cắt ở 2048',sum(l[4]=='length' for l in lead),'/',len(lead))
# số token chunk thật = prompt - khung

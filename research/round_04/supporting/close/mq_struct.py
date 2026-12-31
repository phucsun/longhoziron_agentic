"""Cấu trúc MuSiQue DIAG (100 câu, tập phát triển; KHÔNG đọc tập xác nhận): tiêu đề đoạn của chặng k có được nhắc trong câu hỏi/đoạn các chặng trước không?"""
import json,re,frontier as F
from common_log import L,H
from run import norm
D=json.load(open(H+'/../parser_pilot/data/musique16k_diag.json'));n=ok=tot=al=0;w=[]
for r in D:
    ix=L.IX(r['context']);T=F.titles(ix);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];tx=r['input'];S=set();good=True
    for h in r['hops']:
        j=num.index(h['doc']);b=set(F.frontier(ix,tx,S,T));tot+=1;hit=j in b;ok+=hit;s=ix(h['q'].replace('#','')+' '+tx[-400:]);m=max(s);al+=hit or s[j]>=.7*m;w.append(len(b));good&=hit;S.add(j);tx+=' '+ix.P[j]
    n+=good
print(len(D),'câu,',tot,'chặng | tiêu đề đoạn vàng nằm trong biên',ok,f'{100*ok/tot:.0f}% | mọi chặng',n,'| biên TB',round(sum(w)/len(w),1),'đoạn | biên hoặc BM25≥0,7',f'{100*al/tot:.0f}%')

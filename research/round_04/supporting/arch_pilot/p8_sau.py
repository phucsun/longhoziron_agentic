"""THĂM DÒ sau P8: vì sao R5 hết lượt mà không trả lời."""
import json,collections,p8_closed as P
D=[r['id'] for r in P.data('14k')[140:]];X=P.rdu('p8_R5_14k.jsonl');Y=P.rdu('p8_RA_14k.jsonl');B={i:e['A'] for i,e in P.rdu(P.P+'/e2s.jsonl').items()};G={i:X[i]['gold'] for i in D}
na=lambda e:P.tag(e['trace'])=='No answer found'
def inn(e,g):return bool(P.sub_em(json.dumps([r['found'] for r in e['rounds']],ensure_ascii=False),g))
z=[i for i in D if na(X[i])]
for n,Z in(('B1',B),('R5',X),('RA',Y)):
    h=[i for i in D if inn(Z[i],G[i])];print(n,'đáp án có mặt trong thứ công cụ trả về',len(h),'/116 | có mà bỏ trả lời',sum(na(Z[i]) for i in h),'| có mà sai',sum(not Z[i]['sub_em'] for i in h),'| status',dict(collections.Counter(Z[i]['status'] for i in D)))
print('ca R5 bỏ: đáp án đã có',sum(inn(X[i],G[i]) for i in z),'/',len(z),'| số truy vấn',[len(X[i]['rounds']) for i in z],'| rỗng',[sum(not r['found'] for r in X[i]['rounds']) for i in z])
for i in z[:6]:
    t=X[i]['trace'];print('--',i,G[i],'| B1',P.tag(B[i]['trace'])[:40],'| số ký tự',len(t));print(t[-420:].replace('\n',' '))

def lan1(e,g):return next((k for k,r in enumerate(e['rounds'],1) if P.sub_em(json.dumps(r['found'],ensure_ascii=False),g)),None)
print('ca R5 bỏ: vòng đầu tiên đáp án xuất hiện',[lan1(X[i],G[i]) for i in z])
e=X['hqa-128']
for k,r in enumerate(e['rounds'],1):print(k,r['q'][:90],'->',[(a,v['evidence'][:45].replace('\n',' ')) for a,v in r['found'].items()][:5])

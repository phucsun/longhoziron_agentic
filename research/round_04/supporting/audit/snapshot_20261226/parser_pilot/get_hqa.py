import json,urllib.request,concurrent.futures as cf,time
D=json.load(open('data/hqa_100.json'))
def row(r):
    u=f"https://datasets-server.huggingface.co/rows?dataset=hotpotqa/hotpot_qa&config=distractor&split=validation&offset={r['index']}&length=1"
    for k in range(3):
        try:
            x=json.load(urllib.request.urlopen(u,timeout=12))['rows'][0]['row'];return dict(question=x['question'],type=x['type'],supporting_facts=[[t,s] for t,s in zip(x['supporting_facts']['title'],x['supporting_facts']['sent_id'])])
        except Exception as e: err=e;time.sleep(2)
    return dict(question=None,err=repr(err))
r=row(D[0]);print(r,'|',D[0]['input'])
if r['question'] and r['question'].strip()==D[0]['input'].strip():
    with cf.ThreadPoolExecutor(4) as ex: O=list(ex.map(row,D))
    print('khớp',sum((o['question'] or '').strip()==d['input'].strip() for o,d in zip(O,D)),'lỗi',[o for o in O if not o['question']][:2]);json.dump([o for o in O if o['question']],open('data/hotpot_dev.json','w'))

"""Generate decisions before computing the evaluation targets."""
from comparisons import *
from design import fixtures,oracle_rows,K
import json,secrets,hashlib

def execute(record,method):
    rows,r,h=record['rows'],record['r'],record['history']
    es=transfer(GRAMMAR,h,K)
    menu=[Query(x,allowed=x in record['allowed'],error=record['error'] if x<=K else 0)
          for x in range(K+2)]
    queries=[]
    def ask(x):
        assert x in record['allowed'] and not queries
        queries.append(x)
        return record['answers'][x]
    result=choose(method,es,rows,K,r,menu,ask,record['seed'],
                  (lambda:list(oracle_rows(record))) if method=='oracle' else None)
    assert result['cost']==len(queries)
    result['history_fit']=len(es)
    return result

def run(seed,path):
    with path.open('x') as fp:
        for i,c in enumerate(fixtures(seed)):
            d={m:execute(c,m) for m in METHODS}
            fp.write(json.dumps(dict(i=i,case=c,decisions=d))+'\n')
if __name__=='__main__':
    seed=secrets.randbits(64)
    with open('seed.txt','x') as f:f.write(str(seed)+'\n')
    run(seed,Path('confirmation.jsonl'))

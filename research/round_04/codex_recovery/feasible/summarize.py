from common import *
def show():
    A=rows('oracle.jsonl')
    for subset in [A,[r for r in A if r['base']]]:
        B=[b for a in subset for b in a['b']]
        print('total,tie,active,change',len(B),sum(b['tie'] for b in B),sum(b['active'] for b in B),sum(b['early']['q']!=b['constrained']['q'] for b in B))
        for k in ('early','support','union'):
            print('C4 minus',k,ci(subset,lambda r:statistics.mean(x[k]['loss']-x['constrained']['loss'] for x in r['b'])))
    for i in range(3):
        print(i+1,'oracle',[sum(a['b'][i][k][0] for a in A) for k in ['eligible','unrestricted']])
    T=rows('transfer.jsonl')
    assert len(T)==240 and all('fail' not in x for x in T)
    for k in ('types','errors','exceptions'):
        print(k,sum((C(x[k]) for x in T),C()),C(v for r in T for v in r[k]))
    for k in ('constant','missed','spurious','novel','qty'):print(k,sum(len(r[k]) for r in rows('roots.jsonl')))
    B=[x for x in T if x['errors']]
    print('transfer',len(B),sum(r['damage'] for r in B),sum(r['base'] for r in B),sum(r['flagged'] for r in B))
    for k in B[0]['results']:print(k,100*(1-sum(statistics.mean(r['results'][k]) for r in B)/sum(r['damage'] for r in B)))
    a=rows('info.jsonl')
    for j in range(4):
        print(a[0]['info'][j]['extra'],statistics.mean(x['info'][j]['meanmatch'] for x in a),sum(x['info'][j]['ambiguous'] for x in a),sum(x['info'][j]['classes']>1 for x in a))
    for name in ['plain','guard']:
        a=rows('c6.jsonl')
        print(name,'raw and distinct',sum(r['arms'][name]['raw'] for r in a),sum(r['arms'][name]['worlds'] for r in a))
        votes=[x for r in a for x in r['arms'][name]['risk']]
        print('unanimous edits, errors',sum(b==1 for y,b in votes),sum(y and b==1 for y,b in votes))
    print('C7 outside',sum(v['outside'] for r in rows('c7.jsonl') for v in r['arms']['new-update']))
if __name__=='__main__':show()

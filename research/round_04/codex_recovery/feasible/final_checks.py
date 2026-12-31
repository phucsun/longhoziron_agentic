from common import *
from c5 import Cube
from metrics import risk
def main():
    data=rows('metrics.jsonl')
    A=rows('c8.jsonl')
    B=rows('c9.jsonl')
    for r,x,y,(s,w,a) in zip(data,A,B,load(),strict=True):
        assert r['seed']==x['seed']==y['seed']==s
        r['m'].update(x['m'],rebase=y['m'])
        g=Graph(w['s0'],w['E'],[a['DIV'][0][0],I.M.rules(s)[0]])
        for b,v in enumerate(y['m'],1):
            assert len(set(v['q']))==b and v['q']==sorted(v['q']) and v['q'][0]==x['m']['static'][b-1]['q'][0]
            assert g.distance(g.run(1,v['q']),g.targets[1])==v['loss']
    def avg(r,k,v='loss'):return statistics.mean(x[v] for x in r['m'][k])
    for k in ('adaptive','static-stop','static','rebase'):
        print(k,'loss by b',[sum(r['m'][k][b]['loss'] for r in data) for b in range(3)])
        print('means',[(v,round(sum(avg(r,k,v) for r in data),3)) for v in ('loss','bad','broken','lost','inv','queries')])
        for base in ('static-stop','guard','constrained'):print(k,base,ci(data,lambda r:avg(r,base)-avg(r,k)))
    print('predicted',[sum(sum(p[j] for p in r['pred'])/3 for r in A) for j in range(3)])
    print('ood',sum(v['ood'] for r in A for v in r['m']['adaptive']))
    print('time',sum(x['seconds'] for x in A),sum(x['seconds'] for x in B))
    for k in ('support','early','cover','constrained','guard','new-update','adaptive','rebase'):
        print(k,'by b',[sum(r['m'][k][b]['loss'] for r in data) for b in range(3)])
    for k in ('DIV','TGTA','IND3'):
        p=[]
        for s,w,a in load():
            v=[flat(x[1]) for x in a[k]];b=flat(w['st']);t=flat(w['rt'])
            p.extend((v[0].get(q)!=t.get(q),statistics.mean(u.get(q)==v[0].get(q) for u in v)) for q in b.keys()|v[0].keys() if b.get(q)!=v[0].get(q))
        print(k,[risk(p,c) for c in (.5,.75,1)])
    for r in rows('c6.jsonl'):
        assert len(r['arms']['guard']['keys'])==len(set(r['arms']['guard']['keys']))
    print('single-call verification errors and gains')
    for file,k in [('c5','product'),('c6','guard')]:
        a=rows(file+'.jsonl')
        print(k,C((int(v[0]>0),int(v[2]>0),int(r['arms'][k]['effects'][q][0]>0),int(r['arms'][k]['effects'][q][2]>0)) for r,z in zip(a,rows('c5.jsonl'),strict=True) for q,v in z['truth'].items()))
if __name__=='__main__':main()

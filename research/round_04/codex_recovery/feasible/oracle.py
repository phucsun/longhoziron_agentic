from common import *
def scan(s,w,arms):
    scores,_,base=evidence(source(s),w['s0'],w['E'])
    W,_,peak=influence(source(s),w['s0'],w['E'],scores,base)
    opts=select(W,scores,s,peak)
    lab=Graph(w['s0'],w['E'],[arms['DIV'][0][0],I.M.rules(s)[0]])
    allids=[e['id'] for e in lab.events if e['writer']!='user']
    L=lambda q:lab.distance(lab.run(1,q),lab.targets[1])
    out=dict(seed=s,damage=loss(w['st'],w['rt']),base=L(()),eligible=len(scores),all=len(allids),
             unlimited=L(set(scores)),full=L(set(allids)),b=[])
    for b in (1,2,3):
        v=sorted(scores.values())[b-1]
        p=[peak[i] for i in scores if scores[i]==v]
        cut=b-sum(x<v for x in scores.values())
        tied=len(p)>cut
        row=dict(tie=tied,active=tied and len(set(p))>1,groupsize=len(p),cut=cut)
        for key in ('early','support','constrained','union'):
            a=opts[key,b]
            row[key]=dict(q=sorted(set(tuple(sorted(q)) for q in a)),loss=statistics.mean(L(q) for q in a))
        for name,ids in [('eligible',lab.ids),('unrestricted',allids)]:
            row[name]=min((L(q),q) for q in itertools.combinations(ids,b))
        out['b'].append(row)
    return out
if __name__=='__main__':
    for a in load():print(json.dumps(scan(*a)))

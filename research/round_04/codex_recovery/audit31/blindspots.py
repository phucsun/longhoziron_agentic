"""Evaluator-only all-permitted answers. This is outside the one-query policy budget."""
from collections import Counter
from policy31 import envelope,active
from forensic import panel,save,actual,verdict
from check31 import programs,compatible

def all_answers():
    observations=[]
    bank=programs()
    for j in panel():
        c,r=j['case'],j['case']['r']
        rows=c['rows']+[(q,c['answers'][str(q)],c['error']) for q in c['allowed'] if q<7]
        meter=c['answers']['7'] if 7 in c['allowed'] else None
        real=tuple(actual(c['kind'],c['a'],c['u'],x) for x in range(7))+(c['u'],)
        lo,hi=envelope(rows,6)
        assert lo[r]<=real[r]<=hi[r]
        full=[v for fs in bank for v in fs if compatible(v,rows) and (meter is None or v[7]==meter)]
        assert Counter(full)==Counter(v+(u,) for _,_,u,v in active.compatible(active.GRAMMAR,rows,6,meter))
        transferred=active.transfer(active.GRAMMAR,c['history'],6)
        narrow=[v+(u,) for _,_,u,v in active.compatible(transferred,rows,6,meter)]
        # Is there a concrete in-class alternative explaining every measurement?
        examples=[(e,a,u,v) for e,a,u,v in active.compatible(active.GRAMMAR,rows,6,meter) if v[r]!=real[r]]
        eg=min(examples,key=lambda w:len(repr(w[0]))) if examples else None
        observations.append(dict(i=j['i'],group=c['group'],r=r,real=real,y=real[r],reads=len(c['allowed']),
                         P=verdict(narrow,r),R=verdict(full,r),lo=lo[r],hi=hi[r],different_R_witness=eg))
    save('blindspots.csv',observations)
    for m in ('P','R'):
        print(m,Counter('empty' if t[m]=='X' else 'ambiguous' if len(t[m])>1 else
                        'correct' if int(t[m])==t['y'] else 'wrong' for t in observations))
    print('fully indistinguishable in order class',sum(t['lo']!=t['hi'] for t in observations))
    for d in observations:
        if d['i'] in (3,23,63,71,79):
            print(d['i'],d['P'],d['R'],(d['lo'],d['hi']),d['different_R_witness'])
if __name__=='__main__':all_answers()

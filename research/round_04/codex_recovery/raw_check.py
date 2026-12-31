"""Conservative reading of v4 protocol: use raw number of final changed cells."""
from witness import *
from mutate import source,load
from replay import Graph
from paired import compare
import inspect

# Change exactly the weighting, fail if implementation has drifted.
text=inspect.getsource(influence)
assert text.count('len(changes)/(1+count[key])')==1
exec(text.replace('len(changes)/(1+count[key])','len(changes)'))
def one(s,w,arms):
    src=source(s)
    x,E=w['s0'],w['E']
    scores,_,base=evidence(src,x,E)
    W,stats,peak=influence(src,x,E,scores,base)
    opts=select(W,scores,s,peak)
    p={k:v for k,v in opts.items() if k[0] in ('constrained','support','early')}
    row=evaluate(s,w,{'DIV':[arms['DIV'][0]]},lambda g,s:p)
    row['arms']['h0']=row['arms'].pop('DIV')
    return row
if __name__=='__main__':
    for args in load():print(json.dumps(one(*args)),flush=True)

import sys
sys.path[:0]=['../parser_pilot']
from run import norm
def has(G,t): t=f' {norm(t)} ';return any(f' {norm(g)} ' in t for g in G if len(norm(g))>=4 or norm(g).isdigit())
def cmpq(o,e): return o['type'] in('comparison','bridge_comparison') or norm(str(e['gold'][0])) in('yes','no')

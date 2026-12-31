import cbe
from oracle import gold
from concurrent.futures import ThreadPoolExecutor
C=[c for s in range(909,917) for c in cbe.inst(s)['linkable']]
with ThreadPoolExecutor(2) as ex: O=list(ex.map(lambda c:cbe.extract('',c),C))
tp=sum(len(set(o)&set(gold(c))) for c,o in zip(C,O));print('recall %.2f precision %.2f'%(tp/sum(len(gold(c)) for c in C),tp/sum(len(set(o)) for o in O)))

from four_binary_q import *
from pathlib import Path
import json
P=Path(__file__)
def branches():
    for e,b,j in cases():
        f,ids=expand(e,b,j)
        if closure(f,ids):continue
        for both in [False,True] if j else [False]:
            events=f|({('W1',30),('E2',35)} if both else set())
            if not closure(events,ids):yield e,b,j,both,events,ids
def frontier(f,ids):
    suffix=[(k,t) for k,l in [('W1',96),('E2',106)] for t in range(l,len(data[k]))]
    ids=ids|{x:2222+i for i,x in enumerate(suffix)}
    if all(closure(f|set(add),{x:v for x,v in ids.items() if x[1]<(97 if x[0]=='W1' else 107)}) for add in ([],[('W1',96)],[('E2',106)],[('W1',96),('E2',106)])):return None,[]
    for n in range(5):
        allowed=[add for add in combinations(suffix,n) if not closure(f|set(add),ids)]
        if allowed:return n,allowed
if __name__=='__main__':
    for e,b,j,both,f,ids in branches():
        n,c=frontier(f,ids)
        print(e,j,both,n,len(c),c[:8])

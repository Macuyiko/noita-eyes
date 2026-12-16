"""Verify the width-17 obstruction independently by include/exclude recursion."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
raw=(root/'data/corpus.json').read_bytes()
rows=json.loads(raw)['full']
forbidden=[1<<x for x in range(83)]
for row in rows.values():
    for i in range(2,len(row)):
        a,b=row[i-1:i+1]
        forbidden[a]|=1<<b
        forbidden[b]|=1<<a

found=[]
def visit(avail,chosen,k):
    if k==0:
        found.append(chosen)
    elif avail.bit_count()>=k:
        v=(avail&-avail).bit_length()-1
        visit(avail^(1<<v),chosen,k)
        visit(avail & ~forbidden[v],chosen|(1<<v),k-1)

visit((1<<83)-1,0,17)
pairs=[(a,b) for a,b in combinations(found,2) if a&b==0]
assert all(c&(a|b) for a,b in pairs for c in found)
assert len(found)==1018 and len(pairs)==10
print('Corpus',sha256(raw).hexdigest(),'independent sets',len(found),
      'disjoint pairs',len(pairs),'triples',0)

import hashlib
import itertools
import json
from pathlib import Path

from run import HERE, ROOT, maps

rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert len(rows)==9 and sum(map(len,rows.values()))==1036
ops,_,main=maps(rows)
fixed={x for x,y in ops[3].items() if x==y}
assert len(fixed)==10
retained=[]
for pair in itertools.combinations(range(83),2):
    subset=set(pair)
    if subset&set(main):
        continue
    if any((x in subset)!=(y in subset) for op in ops for x,y in op.items()):
        continue
    if len(fixed-subset)>9:
        continue
    retained.append(list(pair))

# Independent exact characterization: an invariant pair is a union of
# entire connected components. No direction or closure code is reused.
graph={x:set() for x in range(83)}
for op in ops:
    for x,y in op.items():
        graph[x].add(y);graph[y].add(x)
components=[];remaining=set(range(83))
while remaining:
    component={min(remaining)}
    while True:
        more=component|set().union(*(graph[x] for x in component))
        if more==component:
            break
        component=more
    components.append(component);remaining-=component
single=[next(iter(c)) for c in components if len(c)==1]
alternatives=[set(x) for x in itertools.combinations(single,2)]
alternatives += [c for c in components if len(c)==2]
expected=sorted(sorted(x) for x in alternatives if len(fixed-x)<=9 and not(x&set(main)))
assert retained==expected
assert all(set(p)&{14,48} for p in retained)
files=[ROOT/'data/corpus.json',HERE/'run.py',HERE/'EXTRAS_PLAN.md',Path(__file__)]
out=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
         full_corpus_symbols=1036,coordinates='zero-based header-inclusive half-open',
         fixed=sorted(fixed),pairs=retained,component_sizes=sorted(map(len,components)),
         pair_budget=3403)
(HERE/'extras.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2))

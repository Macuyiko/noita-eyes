"""Independent weighted partition audit and one-panel periodic-clock contradictions."""
import json,itertools
from collections import Counter
from pathlib import Path
from hashlib import sha256
from static_notch_clock import CORPUS,ties
p=Path(__file__)
data=json.loads(CORPUS.read_bytes())['full']
old=p.with_name('static_notch_clock.json')
result=json.loads(old.read_bytes())
groups=ties(data)
edges=Counter(tuple(sorted((data[k][t],data[j][u]))) for es in groups.values() for (k,t),(j,u) in es)
conflict={tuple(sorted((x,y))) for a,b in itertools.combinations(data.values(),2) for x,y in zip(a[1:],b[1:]) if x!=y}
vertices={x for e in edges for x in e}
parts=[]
while vertices:
    stack=[min(vertices)]
    for x in stack:
        for a,b in edges:
            if x in (a,b):
                y=b if x==a else a
                if y not in stack:stack.append(y)
    vertices-=set(stack)
    def score(i,blocks):
        if i==len(stack):
            return sum(edges[tuple(sorted(pair))] for block in blocks for pair in itertools.combinations(block,2))
        x=stack[i]
        options=[score(i+1,blocks+[[x]])]
        for j,block in enumerate(blocks):
            if all(tuple(sorted((x,y))) not in conflict for y in block):
                options.append(score(i+1,blocks[:j]+[block+[x]]+blocks[j+1:]))
        return max(options)
    parts.append((stack,score(0,[])))
assert sum(v for _,v in parts)==sum(edges.values())-result['same_start_repair']['cost']
p83=[]
for k,row in data.items():
    for i in range(1,len(row)-83):
        pair=tuple(sorted((row[i],row[i+83])))
        if pair in edges:
            source=[(name,l,r) for name,es in groups.items() for l,r in es if tuple(sorted((data[l[0]][l[1]],data[r[0]][r[1]])))==pair]
            p83.append(dict(panel=k,raw=[i,i+83],pair=pair,source=source))
print(parts,p83[:2])
p.with_suffix('.json').write_text(json.dumps(dict(components=parts,direct_period83=p83,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,old,p.with_name('static_notch_clock.py'))}),indent=1))

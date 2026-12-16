from collections import deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]


def canon(indices,n):
    return min(tuple(sorted((x-y)%n for x in indices)) for y in indices)


def inverse(n,dest):
    shifted = list(range(1,n))+[0]
    shifted.insert(dest,shifted.pop(2))
    return shifted


def graph(n,k,slot):
    states = {canon((0,*tail),n) for tail in combinations(range(1,n),k-1)}
    inverse_map = inverse(n,slot)
    origin = inverse_map.index(0)
    danger = {state for state in states if any((a+1)%n in state for a in state)}
    depth = dict.fromkeys(danger,0)
    queue = deque(danger)
    while queue:
        state = queue.popleft()
        for selected in state:
            offset = (selected-origin)%n
            previous = canon(tuple(inverse_map[(a-offset)%n] for a in state),n)
            assert previous in states
            if previous not in depth:
                depth[previous] = depth[state]+1
                queue.append(previous)
    return states-depth.keys(),len(states),max(depth.values(),default=0)


def check_inverse():
    for n in (7,9,11):
        for dest in range(1,n):
            back = inverse(n,dest)
            for a,b in combinations(range(n),2):
                cards = [int(i in (a,b)) for i in range(n)]
                for selected in (a,b):
                    result = [cards[(selected+j)%n] for j in back]
                    pos = result.index(1,back.index(0))
                    assert pos==back.index(0)
                    reconstructed = {back[i] for i,x in enumerate(result) if x}
                    assert reconstructed=={0,(b-a)%n if selected==a else (a-b)%n}


check_inverse()
source = root/"data/corpus.json"
panels = json.loads(source.read_bytes())["full"]
assert sum(map(len,panels.values()))==1036
cohort = [panels[n] for n in ("E1","W1","E2")]
assert len({tuple(r[1:25]) for r in cohort})==1 and len({r[25] for r in cohort})==3
results = {}
for slot in range(1,83):
    counts = {}
    for k in (2,3):
        safe,total,depth = graph(83,k,slot)
        counts[k] = dict(total=total,safe=len(safe),max_depth=depth,first_safe=min(safe,default=None))
    results[slot] = counts
    print(slot,counts[2]["safe"],counts[3]["safe"],flush=True)
paths = (source,here/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")

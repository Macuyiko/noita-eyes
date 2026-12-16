import ctypes as ct
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import random
import tempfile

here = Path(__file__).resolve().parent
src = here.parent / "data/corpus.json"
rows = list(json.loads(src.read_bytes())["full"].values())
dll = ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_pair1454.dll"))
def load(panels):
    assert len(panels)==9 and max(map(len,panels))<=160
    dll.init((ct.c_int*1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))
h = {s for s in range(83) if s*25%83 in (*range(25),*range(50,58))}
rng = random.Random(1454)
initial = list(range(83))
rng.shuffle(initial)
geom = rng.sample(range(83),4)
swap = dict(zip(geom,[geom[1],geom[0],geom[3],geom[2]]))
panels = []
for row in rows:
    deck = initial.copy()
    panel = []
    for _ in row:
        s = rng.choice(sorted(h))
        panel.append(deck[s])
        if s%2 and (swap.get(s,s)+1)%83 not in h:
            for a,b in (geom[:2],geom[2:]):
                deck[a],deck[b] = deck[b],deck[a]
        deck = deck[-1:]+deck[:-1]
    panels.append(panel)
load(panels)
for _ in range(24):
    x,y = rng.sample(range(83),2)
    assert dll.fixedpair(*geom,x,y,initial.index(x),initial.index(y))

# Forward tuple-set oracle for independently varied short synthetic panels.
for _ in range(80):
    panels=[[rng.randrange(3) for _ in range(rng.randrange(1,9))] for j in range(9)]
    # Vary signal density and generate both satisfiable and impossible queries.
    if _%2: panels=[[0 if t==0 else 2 for t in range(len(r))] for r in panels]
    load(panels)
    s,t=rng.sample(range(83),2)
    feasible=True
    for row in panels:
        states={(s,t)}
        for obs in row:
            nxt=set()
            for u,v in states:
                read=(u,v)[obs] if obs<2 else None
                if read is not None and read not in h:continue
                nxt.add(((u+1)%83,(v+1)%83))
                if read is None or (swap.get(read,read)+1)%83 not in h:
                    nxt.add(((swap.get(u,u)+1)%83,(swap.get(v,v)+1)%83))
            states=nxt
        feasible &= bool(states)
    assert bool(dll.fixedpair(*geom,0,1,s,t))==feasible
load(rows)
def scan(a,mask):
    counts=(ct.c_int64*8)()
    dll.sample(a,counts,mask)
    return list(counts)
with ThreadPoolExecutor(16) as pool:
    counts=list(map(sum,zip(*pool.map(lambda a:scan(a,63),range(80)))))
    census=list(map(sum,zip(*pool.map(lambda a:scan(a,0),range(80)))))
assert sum(census)==5512860 and sum(census[1:])==105614
result=dict(census=census,counts=counts,coordinates="full raw0 nine panels, retrospective",
    sample="mixed geometry id modulo 64 equals zero; 6 pairs in lexicographic rank order among four smallest single-card domains",
    planted_key_sha256=hashlib.sha256(bytes(initial+geom)).hexdigest(),
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
    (src,Path(__file__),here/'free_trigger_pair_sample.c',here/'free_trigger_guard.c',here/'free_trigger_scan.c')})
(here/'free_trigger_pair_sample.json').write_text(json.dumps(result,indent=2))
print(counts,census)

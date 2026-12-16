import ctypes as ct
import hashlib
import json
import random
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=list(json.loads(src.read_bytes())["full"].values())
dll=ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_open1455.dll"))
def load(panels):
    assert len(panels)==9 and all(12<=len(r)<=160 for r in panels)
    dll.init((ct.c_int*1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))
h=sorted(s for s in range(83) if s*25%83 in (*range(25),*range(50,58)))
rng=random.Random(1455)
key_hashes=[]
for n in range(4):
    initial=rng.sample(range(83),83)
    geom=rng.sample(range(83),4)
    swap=dict(zip(geom,[geom[1],geom[0],geom[3],geom[2]]))
    panels=[]
    for row in rows:
        deck=initial.copy()
        panel=[]
        for _ in row:
            s=rng.choice(h)
            panel.append(deck[s])
            if (s+n)%3 and (swap.get(s,s)+1)%83 not in h:
                for a,b in (geom[:2],geom[2:]):
                    deck[a],deck[b]=deck[b],deck[a]
            deck=deck[-1:]+deck[:-1]
        panels.append(panel)
    load(panels)
    roots=(ct.c_int*83)(*(initial.index(x) for x in range(83)))
    assert dll.opening(*geom,roots)==4
    key_hashes.append(hashlib.sha256(bytes([n]+initial+geom)).hexdigest())
load(rows)
def scan(a):
    counts=(ct.c_int64*19)()
    dll.survey(a,counts)
    return list(counts)
with ThreadPoolExecutor(16) as pool:
    counts=list(map(sum,zip(*pool.map(scan,range(80)))))
result=dict(counts=counts,plant_key_hashes=key_hashes,coordinates="all nine raw0 openings [0:12), full-corpus guarded domains",
    sample_mask=1023,counts_order="failed N1454, failed pass 1/2/3/4, survived, then maximal ordinary-only joint prefix depths 0..12",hashes={
    p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [src,Path(__file__),
    *(here/f for f in ("free_trigger_open.c","free_trigger_pair_sample.c","free_trigger_guard.c","free_trigger_scan.c"))]})
(here/"free_trigger_open.json").write_text(json.dumps(result,indent=2))
print(counts)

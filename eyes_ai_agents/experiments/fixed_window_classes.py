import ctypes as ct
import hashlib
import json
import random
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=list(json.loads(src.read_bytes())["full"].values())
dll=ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_classes1456.dll"))
def load(panels):
    assert len(panels)==9 and all(len(r)<=160 for r in panels)
    dll.init((ct.c_int*1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))
rng=random.Random(1456)
heads=[s for s in range(83) if s*25%83 in (*range(25),*range(50,58))]
hashes=[]
for small in (0,1):
    initial=rng.sample(range(83),83)
    while True:
        geom=rng.sample(range(83),4)
        swap=dict(zip(geom,(geom[1],geom[0],geom[3],geom[2])))
        special=[s for s in heads if (s*25%83>=50)==small]
        if set(special)&set(geom) and all((swap.get(s,s)+1)%83 not in heads for s in special):break
    panels=[]
    for row in rows:
        deck=initial.copy()
        panel=[]
        for _ in row:
            s=rng.choice(heads)
            panel.append(deck[s])
            if s in special:
                for a,b in (geom[:2],geom[2:]):deck[a],deck[b]=deck[b],deck[a]
            deck=deck[-1:]+deck[:-1]
        panels.append(panel)
    load(panels)
    root=(ct.c_int*83)(*(initial.index(x) for x in range(83)))
    assert dll.planted(*geom,small,root)
    for i in range(24):
        x,y=rng.sample(range(83),2)
        assert dll.pairplant(*geom,small,x,y,root[x],root[y])
    hashes.append(hashlib.sha256(bytes([small]+initial+geom)).hexdigest())
load(rows)
mask=int(sys.argv[1]) if len(sys.argv)>1 else 0
def scan(a):
    counts=(ct.c_int64*6)()
    dll.census(a,counts,mask)
    return list(counts)
with ThreadPoolExecutor(16) as pool:
    counts=list(map(sum,zip(*pool.map(scan,range(80)))))
print(counts)
if not mask:
    assert counts[0]==85629
    result=dict(counts=counts,order="N1454, any endpoint classes, large trigger singles/pairs, small trigger singles/pairs",
                coords="all nine panels raw0 shared reset, cut25; physical heads 0..24 and 50..57",
                control_keys=hashes,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                [src,Path(__file__),*(here/n for n in ("fixed_window_classes.c","free_trigger_pair_sample.c","free_trigger_guard.c","free_trigger_scan.c"))]})
    (here/"fixed_window_classes.json").write_text(json.dumps(result,indent=2))

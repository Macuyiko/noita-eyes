import ctypes as ct
import hashlib
import itertools
import json
import os
import random
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

here = Path(__file__).resolve().parent
src = here.parent / "data/corpus.json"
rows = list(json.loads(src.read_bytes())["full"].values())
dll = ct.CDLL(str(Path(tempfile.gettempdir()) / "eyes_free_trigger1452.dll"))
h = [i for i in range(83) if i*25%83 in (*range(25), *range(50,58))]
rng = random.Random(1452)

def load(panels):
    assert all(len(row) <= 160 for row in panels)
    dll.init((ct.c_int * 1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))

def positive_control():
    geom = [3,17,40,74]
    init = list(range(83))
    rng.shuffle(init)
    panels = []
    for row in rows:
        deck = init.copy()
        panel = []
        for _ in row:
            slot = rng.choice(h)
            panel.append(deck[slot])
            if slot%3 == 1:
                for a,b in (geom[:2],geom[2:]):
                    deck[a],deck[b] = deck[b],deck[a]
            deck = deck[-1:]+deck[:-1]
        panels.append(panel)
    load(panels)
    assert all(dll.has(x,*geom,init.index(x)) for x in range(83))
    return hashlib.sha256(bytes(init+geom)).hexdigest()

def forward(x, geom, i):
    swap = dict(zip(geom, (geom[1],geom[0],geom[3],geom[2])))
    for row in rows:
        slots = {i}
        for out in row:
            if out == x:
                slots.intersection_update(h)
            if not slots:
                return False
            slots = {(j+1)%83 for s in slots for j in (s,swap.get(s,s))}
    return True

def scan(a):
    counts = (ct.c_int64*84)()
    dll.scan(a,counts)
    return list(counts)

if __name__ == "__main__":
    key_hash = positive_control()
    load(rows)
    for _ in range(100):
        x,i = rng.randrange(83),rng.randrange(83)
        geom = rng.sample(range(83),4)
        assert bool(dll.has(x,*geom,i)) == forward(x,geom,i)
    with ThreadPoolExecutor(max_workers=min(16,os.cpu_count() or 1)) as ex:
        counts = list(map(sum,zip(*ex.map(scan,range(80)))))
    assert sum(counts)==5512860
    result = dict(coords="raw0, header-inclusive, all nine panels",cut=25,
        physical_heads=[*range(25),*range(50,58)],common_root=True,
        order=[60,*range(60),*range(61,83)],failed_after_n_passes=counts[:-1],
        surviving_all=counts[-1],positive_control_key_hash=key_hash,
        positive_control="83 planted root slots retained; 100 forward comparisons",
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                (src,Path(__file__),here/"free_trigger_scan.c")})
    (here/"free_trigger_scan.json").write_text(json.dumps(result,indent=2))
    print(counts)

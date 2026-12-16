"""No-doubles and shared bijection screen. Compile C companion with zig cc -O3 -shared."""
import ctypes as ct
import hashlib
import json
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import random

here = Path(__file__).resolve().parent
dll = ct.CDLL(str(Path(tempfile.gettempdir()) / "eyes_free_guard1453.dll"))
src = here.parent / "data/corpus.json"
rows = list(json.loads(src.read_bytes())["full"].values())
h = {s for s in range(83) if s*25%83 in (*range(25),*range(50,58))}
def load(panels):
    assert len(panels)==9 and max(map(len,panels))<=160
    dll.init((ct.c_int*1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))
assert dll.guard_controls()
# The planted exchange support is outside the read heads, so both rows are safe.
safe = [i for i in range(83) if i not in h]
geom = safe[:4]
rng = random.Random(1453)
initial = list(range(83))
rng.shuffle(initial)
panels = []
for row in rows:
    deck = initial.copy()
    panel = []
    for _ in row:
        slot = rng.choice(sorted(h))
        panel.append(deck[slot])
        if slot%2:
            for a,b in (geom[:2],geom[2:]):
                deck[a],deck[b] = deck[b],deck[a]
        deck = deck[-1:]+deck[:-1]
    panels.append(panel)
assert all(x!=y for r in panels for x,y in zip(r,r[1:]))
load(panels)
assert dll.check(*geom)==2
load(rows)
# Direct forward card motion in physical coordinates, including the no-double guard.
for _ in range(200):
    a,b,c,d = rng.sample(range(83),4)
    x,s = rng.randrange(83),rng.randrange(83)
    pa,pb,pc,pd = [k*25%83 for k in (a,b,c,d)]
    swap = {pa:pb,pb:pa,pc:pd,pd:pc}
    readable = {*range(25),*range(50,58)}
    possible = True
    for panel in rows:
        slots = {s*25%83}
        for out in panel:
            if out==x:
                slots &= readable
            ordinary = {(k+25)%83 for k in slots}
            special = {(swap.get(k,k)+25)%83 for k in slots}
            slots = ordinary | (special-readable if out==x else special)
            if not slots:
                possible = False
                break
        if not possible:
            break
    assert bool(dll.guarded_has(x,a,b,c,d,s))==possible
def scan(a):
    counts = (ct.c_int64*3)()
    dll.guards(a,counts)
    return list(counts)
with ThreadPoolExecutor(16) as pool:
    counts = list(map(sum,zip(*pool.map(scan,range(80)))))
assert sum(counts)==5512860 and sum(counts[1:])<=385970
result = dict(coords="full nine raw0 panels",cut=25,physical_read_slots=[*range(25),*range(50,58)],
              failed_single=counts[0],failed_matching=counts[1],passed_matching=counts[2],
              plant_key_hash=hashlib.sha256(bytes(initial+geom)).hexdigest(),
              controls="full-length no-doubles plant retained, three matching fixtures, 200 forward physical-slot comparisons",
              hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                      [src,here/"free_trigger_guard.c",here/"free_trigger_scan.c",
                       Path(__file__)]})
(here/"free_trigger_guard.json").write_text(json.dumps(result,indent=2))
print(counts)

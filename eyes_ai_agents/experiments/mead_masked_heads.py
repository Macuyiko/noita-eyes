"""Single-cell completion under fixed-head closure, with explicit partition witnesses."""
import hashlib
import json
from pathlib import Path
import numpy as np
from allomorph_transcribing import passes

here = Path(__file__).resolve().parent
src = here / "mead_class_screen.md"
corpus = here.parent / "data/corpus.json"
txt = src.read_text().split("Plaintext candidate: ")[1].splitlines()[0]
alphabet = sorted(set(txt)) + ["~"]
assert "~" not in txt
row = json.loads(corpus.read_bytes())["full"]["E4"][1:119]

def coloring(seed):
    return np.array([int(hashlib.sha256(f"eyes-class-{seed}{ch}".encode()).digest()[0]<128)
                     for ch in alphabet])

seeds = [*range(16),129]
maps = [coloring(i) for i in seeds]

def plant():
    groups = coloring(129)
    deck = list(range(83))
    ct = []
    for ch in txt:
        a = alphabet.index(ch)
        ct.append(deck[a])
        step = 2 if groups[a] else 5
        deck = deck[step:]+deck[:step]
        if not groups[a]:
            deck[2],deck[20] = deck[20],deck[2]
    return ct

def scan(text,cipher,known):
    pt = np.array([alphabet.index(c) for c in text])
    ct = np.array(cipher)
    records = []
    for t,ch in enumerate(text):
        original = pt[t]
        free = []
        sampled = {}
        oracle = []
        for a,c in enumerate(alphabet):
            pt[t] = a
            if not passes(pt,ct,pt,83):
                continue
            free.append(c)
            if known and passes(pt,ct,maps[-1][pt],83):
                oracle.append(c)
            for seed,mapping in zip(seeds,maps):
                if passes(pt,ct,mapping[pt],83):
                    sampled[c] = seed
                    break
        pt[t] = original
        if known:
            assert ch in oracle and set(oracle)<=sampled.keys()
        records.append(dict(free=free,sampled=sampled,oracle=oracle))
    return records

out = {}
for name,text,ct in [("E4",txt,row),("rotation",txt[17:]+txt[:17],row),("plant",txt,plant())]:
    rs = scan(text,ct,name=="plant")
    out[name]=rs
    for field in (["free","sampled","oracle"] if name=="plant" else ["free","sampled"]):
        sizes = sorted(len(r[field]) for r in rs)
        print(name,field,min(sizes),sizes[58:60],max(sizes),sum(s==1 for s in sizes),
              sum(ch in r[field] for ch,r in zip(text,rs)),flush=True)
out["scope"]="E4 raw[1,119), local t=raw-1; known other 117 characters, 27 observed and one novel head. Sites overlap. Target and rotated text exposed. Held out by algorithm only. Plant key specified in script."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,corpus,Path(__file__),here/"allomorph_transcribing.py")}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))

"""Test all independent local text offsets under the early rank placements."""

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.homophonic_context_source.run import BOOKS, normalize

CORPUS = ROOT/"data/corpus.json"
PLACEMENTS = HERE.parent/"ratio_late_homophones/result.json"
P = 83
INV = [0]+[pow(k,-1,P) for k in range(1,P)]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def known_codes(row, chart):
    codes = []
    for i in range(4,len(row)):
        a,b,c = row[i-2:i+1]
        if a == c:
            codes.append(P-1)
        elif all(chart[x] >= 0 for x in (a,b,c)):
            x,y,z = chart[a],chart[b],chart[c]
            codes.append((z-y)*INV[(y-x)%P]%P)
        else:
            codes.append(None)
    return codes


def comparisons(codes):
    pairs = []
    first = {}
    for j,code in enumerate(codes):
        if code is None:
            continue
        i = first.setdefault(code,j)
        if i != j:
            pairs.append((i,j))
    return pairs


class StartMasks:
    def __init__(self,text,maximum):
        letters = np.array([ord(c) for c in text],np.int32)
        self.size = len(letters)
        self.mask = [0]+[int.from_bytes(np.packbits(letters[:-d] == letters[d:],bitorder="little").tobytes(),"little")
                         for d in range(1,maximum)]
        self.count = [m.bit_count() for m in self.mask]

    def check(self,codes,planted=None):
        n = self.size-len(codes)+1
        candidates = (1<<n)-1
        constraints = comparisons(codes)
        for a,b in sorted(constraints,key=lambda p:(self.count[p[1]-p[0]],p)):
            candidates &= self.mask[b-a] >> a
            if not candidates:
                break
        if planted is not None:
            assert (candidates >> planted) & 1
        return dict(legal=n,retained=candidates.bit_count(),determined=sum(c is not None for c in codes),
                    constraints=len(constraints),sha256=digest(candidates.to_bytes((n+7)//8,"little")))


def plant(source,lengths,seed):
    rng = random.Random(seed)
    q = rng.sample(range(P),P)
    inverse = {v:k for k,v in enumerate(q)}
    known = set(rng.sample(range(P),58))
    alphabet = sorted(set(source))
    assert len(alphabet) <= 82
    counts = alphabet+rng.choices(alphabet,k=82-len(alphabet))
    rng.shuffle(counts)
    options = {c:[i+1 for i,x in enumerate(counts) if x == c] for c in alphabet}
    starts = []
    ciphertext = []
    width = len(source)//9
    bucket_order = rng.sample(range(9),9)
    for n,j in zip(lengths,bucket_order,strict=True):
        start = j*width+rng.randrange(width-n)
        starts.append(start)
        row = rng.sample(range(P),4)
        for c in source[start:start+n-4]:
            a,b = q[row[-2]],q[row[-1]]
            code = rng.choice(options[c])
            row.append(inverse[(b+code*(b-a))%P])
        assert len(row) == n and all(a != b for a,b in zip(row,row[1:]))
        ciphertext.append(row)
    return dict(chart=q,partial=[x if i in known else -1 for i,x in enumerate(q)],
                starts=starts,rows=ciphertext,meaning=counts,seed=seed)


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = [raw["full"][n] for n in raw["names"]]
    lengths = list(map(len,rows))
    assert sum(lengths) == 1036 and len(rows) == 9
    books = {f"{lang}-{p}":normalize(path,p) for lang,path in BOOKS.items() for p in ("letters","spaces")}
    masks = {profile:StartMasks(s,max(lengths)-4) for profile,s in books.items()}
    controls = {}
    for j,profile in enumerate(("en-spaces","fi-letters")):
        fixture = plant(books[profile],lengths,115300+j)
        for k in ("chart","partial"):
            fixture[k+"-domains"] = [masks[profile].check(known_codes(r,fixture[k]),start)
                                     for r,start in zip(fixture["rows"],fixture["starts"],strict=True)]
        controls[profile] = fixture
    frozen = json.loads(PLACEMENTS.read_bytes())
    charts = [q["chart"] for q in frozen["keys"]]
    assert len(charts) == len({tuple(q) for q in charts}) == 144
    assert all(len(q) == P and len(set(q)-{-1}) == 58 and q.count(-1) == 25 for q in charts)
    target = {}
    for profile,mask in masks.items():
        screen = [[mask.check(known_codes(row,q)) for row in rows] for q in charts]
        remain = sum(all(d["retained"] for d in case) for case in screen)
        empty = [sum(case[j]["retained"] == 0 for case in screen) for j in range(9)]
        target[profile] = dict(source_size=mask.size,allows_all_panels=remain,empty=empty,domains=screen)
        print(profile,mask.size,remain,empty,flush=True)
    related = HERE.parent/"homophonic_context_source/run.py"
    receipt = dict(names=raw["names"],target=target,controls=controls,
                   hashes={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in
                           (CORPUS,PLACEMENTS,Path(__file__),HERE/"PLAN.md",related,*BOOKS.values())})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()

import hashlib
import itertools
import json
import random
import time
from bisect import bisect
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
TIES = HERE.parent/"suffix_ring_all_inside/result.json"
BOOKS = HERE.parent/"landing_skip_near_maximum/result.json"
BOUND = HERE.parent/"landing_skip_relative_modes/audit.json"
TRIALS = 8192
P = 83
ZIPF = list(itertools.accumulate(1/r for r in range(1,37)))


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def geometry(rows,ties):
    cells = [(p,t) for p,row in rows.items() for t in range(3,len(row))]
    ids = {x:i for i,x in enumerate(cells)}
    parent = list(range(len(cells)))
    active = set()

    def find(i):
        while parent[i]!=i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for e in ties:
        a,b = (ids[tuple(cell)] for cell in e["cells"])
        parent[find(a)] = find(b)
        active.update((a,b))
    roots = [find(i) for i in range(len(cells))]
    zero = {i for i,(p,t) in enumerate(cells) if rows[p][t]==rows[p][t-2]}
    zero_roots = {roots[i] for i in zero}
    assert zero=={i for i,r in enumerate(roots) if r in zero_roots}
    return cells,roots,zero,active


def setup(rng,books,profile):
    remaining = sorted(set(range(P))-{17,36})
    rng.shuffle(remaining)
    ring = [17,36]+remaining
    codes = books[rng.randrange(len(books))][:]
    if profile:
        dropped = set(rng.sample([u for u in codes if u not in (1,82)],4))
        codes = [u for u in codes if u not in dropped]
    if profile==2:
        rng.shuffle(codes)
    return ring,codes


def sample(rows,trees,books,profile,seed,trace):
    _,parents,zero,tied = trees
    rng = random.Random(seed)
    ring,codes = setup(rng,books,profile)
    ranks = [0]*P
    for i,label in enumerate(ring):
        ranks[label] = i
    assigned = [-1]*len(parents)
    output,plain = {},{}
    at = 0
    partial = tied_occurrences = all_skips = 0
    distinct = set()
    for panel,row in rows.items():
        a,b = (ranks[x] for x in row[1:3])
        previous = None
        new = row[:3] if trace else None
        inputs = [] if trace else None
        for _ in range(3,len(row)):
            root = parents[at]
            u = assigned[root]
            if u<0:
                if at in zero:
                    u = 0
                elif profile==2:
                    u = codes[bisect(ZIPF,rng.random()*ZIPF[-1])]
                elif profile==3 and previous is not None and rng.random()<.25:
                    u = previous
                else:
                    u = codes[rng.randrange(len(codes))]
                assigned[root] = u
            if u:
                previous = u
            c = (a+u)%P
            if c==b:
                c = (c+u)%P
                all_skips += 1
                if at in tied:
                    distinct.add((a,b,c))
                    tied_occurrences += 1
            if trace:
                new.append(ring[c])
                inputs.append(u)
            a,b = b,c
            at += 1
        if trace:
            output[panel],plain[panel] = new,inputs
    assert at==1009
    record = [len(distinct),tied_occurrences,all_skips]
    if not trace:
        return record,None
    packet = dict(seed=seed,ring=ring,codes=codes,rows=output,inputs=plain,record=record)
    return record,packet


def summary(records):
    histogram = Counter(x[0] for x in records)
    return dict(histogram=sorted(histogram.items()),ge7=sum(x>=7 for x in (r[0] for r in records)),
                avg_distinct=sum(r[0] for r in records)/len(records),
                avg_tied=sum(r[1] for r in records)/len(records),
                avg_total=sum(r[2] for r in records)/len(records))


def main():
    out = HERE/"result.json"
    assert not out.exists()
    rows = read(CORPUS)["full"]
    ties = read(TIES)["retained"]
    books = read(BOOKS)["books"]
    assert len(books)==400 and sum(map(len,rows.values()))==1036
    assert read(BOUND)["checks"][0]["cap"]==6 and read(BOUND)["checks"][0]["status"]=="VERIFIED_UNSAT"
    trees = geometry(rows,ties)
    assert len(trees[2])==5
    profiles = []
    for i in range(4):
        source = random.Random(949000+i)
        seeds = [source.getrandbits(64) for _ in range(TRIALS)]
        assert len(set(seeds))==len(seeds)
        records,examples = [],[]
        start = time.monotonic()
        for j,seed in enumerate(seeds):
            record,trace = sample(rows,trees,books,i,seed,j<16)
            records.append(record)
            if trace is not None:
                examples.append(trace)
            assert time.monotonic()-start<120
        report = summary(records)
        print(i,report["ge7"],round(report["avg_distinct"],3),
              round(report["avg_total"],3),round(time.monotonic()-start,3),flush=True)
        profiles.append(dict(generator_seed=949000+i,records=records,examples=examples,summary=report))
    deps = [CORPUS,TIES,BOOKS,BOUND,HERE/"PLAN.md",Path(__file__).resolve()]
    meta = dict(profiles=profiles,tied_cells=len(trees[3]),zero_positions=[trees[0][i] for i in sorted(trees[2])],
                hashes={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in deps})
    out.write_text(json.dumps(meta,separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()

import hashlib
import itertools
import json
import random
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def data_shape(rows, ties):
    neighbor = defaultdict(set)
    for tie in ties:
        left,right = map(tuple,tie["cells"])
        neighbor[left].add(right)
        neighbor[right].add(left)
    keys = dict()
    for cell in sorted(neighbor):
        if cell in keys:
            continue
        pending = [cell]
        keys[cell] = cell
        while pending:
            item = pending.pop()
            for other in neighbor[item]:
                if other not in keys:
                    keys[other] = cell
                    pending.append(other)
    zero = {(p,t) for p,r in rows.items() for t in range(3,len(r)) if r[t]==r[t-2]}
    assert not zero&keys.keys()
    return keys,zero


def run_one(rows, keys, zero, books, kind, seed, details):
    rng = random.Random(seed)
    tail = sorted(set(range(83))-{17,36})
    rng.shuffle(tail)
    ring = [17,36,*tail]
    book = list(books[rng.randrange(400)])
    if kind!=0:
        removed = rng.sample([v for v in book if v!=1 and v!=82],4)
        book = [v for v in book if v not in removed]
    if kind==2:
        rng.shuffle(book)
    weight = list(itertools.accumulate(1/j for j in range(1,37)))
    position = {c:i for i,c in enumerate(ring)}
    values = {}
    full = {}
    stream = {}
    all_skips = 0
    tied_skips = []
    for panel,template in rows.items():
        out = list(template[:3])
        sequence = []
        latest = None
        for i in range(3,len(template)):
            cell = (panel,i)
            key = keys.get(cell,cell)
            if key not in values:
                if cell in zero:
                    values[key] = 0
                elif kind==2:
                    values[key] = book[bisect_right(weight,rng.random()*weight[-1])]
                elif kind==3 and latest is not None and rng.random()<0.25:
                    values[key] = latest
                else:
                    values[key] = book[rng.randrange(len(book))]
            u = values[key]
            if u!=0:
                latest = u
            sequence.append(u)
            a,b = out[-2:]
            first = ring[(position[a]+u)%P]
            skip = first==b
            c = ring[(position[first]+u)%P] if skip else first
            assert c!=b and (c==a)==(cell in zero)
            if skip:
                all_skips += 1
                if cell in keys:
                    tied_skips.append((a,b,c))
            out.append(c)
        if details:
            full[panel],stream[panel] = out,sequence
    record = [len(set(tied_skips)),len(tied_skips),all_skips]
    return record,dict(seed=seed,ring=ring,codes=book,rows=full,inputs=stream,record=record) if details else None


def replay(example, ties, zero):
    code = set(example["codes"])|{0}
    assert not any(2*u%P in code for u in code if u)
    ring = example["ring"]
    positions = {x:i for i,x in enumerate(ring)}
    assert len(positions)==83
    seq = dict()
    for p,row in example["rows"].items():
        for t in range(3,len(row)):
            a,b,c = row[t-2:t+1]
            u = example["inputs"][p][t-3]
            ra,rb,rc = [positions[x] for x in (a,b,c)]
            reverse = []
            for v in code:
                prior = (rc-v)%P
                if prior==rb:
                    prior = (rb-v)%P
                if prior==ra:
                    reverse.append(v)
            assert reverse==[u] and (u==0)==((p,t) in zero)
            seq[p,t] = u
    assert len(seq)==1009
    assert all(seq[tuple(e["cells"][0])]==seq[tuple(e["cells"][1])] for e in ties)


def main():
    path = HERE/"result.json"
    report = read(path)
    for rel,digest in report["hashes"].items():
        assert sha(ROOT/rel)==digest
    rows = read(ROOT/"data/corpus.json")["full"]
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    books = read(HERE.parent/"landing_skip_near_maximum/result.json")["books"]
    keys,zero = data_shape(rows,ties)
    assert len(keys)==report["tied_cells"]
    assert sorted(zero)==sorted(tuple(c) for c in report["zero_positions"])
    verified = []
    for kind,profile in enumerate(report["profiles"]):
        rng = random.Random(949000+kind)
        assert profile["generator_seed"]==949000+kind
        records = profile["records"]
        assert len(records)==8192 and len(profile["examples"])==16
        for i,expected in enumerate(records):
            found,example = run_one(rows,keys,zero,books,kind,rng.getrandbits(64),i<16)
            assert found==expected
            if example is not None:
                assert example==profile["examples"][i]
                replay(example,ties,zero)
        counts = Counter(x[0] for x in records)
        assert [[k,v] for k,v in sorted(counts.items())]==profile["summary"]["histogram"]
        ge7 = sum(counts[k] for k in counts if k>=7)
        assert ge7==profile["summary"]["ge7"]
        verified.append(dict(ge7=ge7,n=len(records),fraction=ge7/len(records),
            maximum=max(counts),mean=sum(k*v for k,v in counts.items())/len(records)))
    result = dict(status="PASS",regenerated=4*8192,inverse_replays=64*1009,tied_cells=len(keys),
                  zero_cells=len(zero),cases=verified,result_sha256=sha(path),checker_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(result)


if __name__=="__main__":
    main()

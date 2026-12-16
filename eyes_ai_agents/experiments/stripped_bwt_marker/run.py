"""Test per-panel BWT columns with the header locating an omitted marker."""

from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import random
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
sys.path.insert(0,str(ROOT))
from experiments.alternating_rank_atlas.run import atlas


MARKER = -1
ALPHABET = 83


def sha(data):
    return sha256(data).hexdigest()


def collations():
    # Arithmetic normalization can change a lexicographic order. Retain its
    # preregistered representatives and add the literal collations too.
    charts = dict.fromkeys(atlas()[0])
    for pole in range(ALPHABET):
        inverse = tuple(pow((x-pole)%ALPHABET,ALPHABET-2,ALPHABET)
                        for x in range(ALPHABET))
        charts[inverse] = None
        charts[tuple(ALPHABET-1-x for x in inverse)] = None
    charts[tuple(reversed(range(ALPHABET)))] = None
    for axes in permutations(range(3)):
        for digit_order in permutations(range(5)):
            seq = sorted(range(ALPHABET),
                         key=lambda x:tuple(digit_order[(x//5**(2-i))%5] for i in axes))
            ranks = [0]*ALPHABET
            for rank,x in enumerate(seq):
                ranks[x] = rank
            charts[tuple(ranks)] = None
    return list(charts)


def encode(word, chart, order):
    full = word + [MARKER]
    ranks = [order if x==MARKER else chart[x]+int(chart[x]>=order) for x in full]
    n = len(full)
    primary = sorted(range(n),key=lambda i:ranks[i:]+ranks[:i])
    column = [full[i-1] for i in primary]
    at = column.index(MARKER)
    return at, column[:at]+column[at+1:]


def plant(seed, shapes, charts, key):
    chart, order, bias = key
    rng = random.Random(seed)
    rows, truth, draws = [],[],[]
    for shape in shapes:
        for count in range(1,101):
            word = rng.choices(range(ALPHABET),k=len(shape)-1)
            at, stripped = encode(word,charts[chart],order)
            if at+bias < ALPHABET:
                break
        else:
            raise AssertionError("No in-range synthetic header")
        assert len(stripped)==len(shape)-1
        rows.append([at+bias]+stripped)
        truth.append(word)
        draws.append(count)
    return dict(seed=seed,key=key,rows=rows,truth=truth,draws=draws)


def prefix_lf(body, chart):
    counts = [0]*ALPHABET
    ordinal = []
    for x in body:
        r = chart[x]
        ordinal.append(counts[r])
        counts[r] += 1
    starts = [0]
    for n in counts:
        starts.append(starts[-1]+n)
    return [starts[chart[x]]+k for x,k in zip(body,ordinal)],starts


def check(lf, h, f):
    n = len(lf)
    if h<0 or h>n:
        return False
    cursor = f
    for _ in range(n):
        if cursor==h:
            return False
        target = lf[cursor-int(cursor>h)]
        cursor = target+int(target>=f)
    assert cursor==h
    return True


def screen(rows, charts):
    counts = [[0]*9 for _ in range(2)]
    candidates = []
    for c, chart in enumerate(charts):
        maps = [prefix_lf(row[1:],chart) for row in rows]
        for bias,order in product(range(2),range(ALPHABET+1)):
            key = [c,order,bias]
            for panel,(row,(lf,starts)) in enumerate(zip(rows,maps)):
                if not check(lf,row[0]-bias,starts[order]):
                    break
                counts[bias][panel] += 1
            else:
                candidates.append(key)
    return dict(counts=counts,complete=candidates)


def decode(row, chart, order, bias):
    h = row[0]-bias
    body = row[1:]
    lf,starts = prefix_lf(body,chart)
    first = starts[order]
    assert check(lf,h,first)
    cursor = first
    result = []
    for _ in body:
        i = cursor-int(cursor>h)
        result.append(body[i])
        target = lf[i]
        cursor = target+int(target>=first)
    return result[::-1]


def main():
    packed = CORPUS.read_bytes()
    rows = list(json.loads(packed)["full"].values())
    assert sum(map(len,rows))==1036
    charts = collations()
    plants = [plant(111101,rows,charts,[0,0,0]),plant(111102,rows,charts,[149,45,1])]
    for p in plants:
        p["fit"] = screen(p["rows"],charts)
        assert p["key"] in p["fit"]["complete"]
        c,s,b = p["key"]
        assert [decode(row,charts[c],s,b) for row in p["rows"][-2:]] == p["truth"][-2:]
        print(p["seed"],p["fit"],flush=True)
    fixed = {r[0] for r in rows}|{5,66}
    free = sorted(set(range(ALPHABET))-fixed)
    moved = random.Random(111190).sample(free,len(free))
    substitution = dict(zip(free,moved))
    renamed = [[substitution.get(x,x) for x in row] for row in rows]
    results = dict(eyes=screen(rows,charts),renamed=screen(renamed,charts))
    for name,out in results.items():
        print(name,out,flush=True)
    receipt = dict(corpus_sha256=sha(packed),chart_sha256=sha(json.dumps(charts).encode()),
                   source_sha256=sha(Path(__file__).read_bytes()), budget=len(charts)*2*84,
                   plants=plants,results=results,substitution=substitution,prior_exposure=True,
                   coordinates="Header raw0. Body raw[1:n). Insertion positions zero-based in augmented BWT column.")
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()

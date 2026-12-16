from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from pysat.formula import IDPool
from pysat.solvers import Glucose4

here = Path(__file__).resolve().parent
root = here.parents[1]
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
data = json.loads((here/"sparse_result.json").read_bytes())
tail = json.loads((here/"tail_result.json").read_bytes())
for record in (data,tail):
    for path,digest in record["hashes"].items():
        assert sha256((root/path).read_bytes()).hexdigest()==digest


def allowed(rows,bits,gap,classes=True,align=True,retained=range(24)):
    pool = IDPool()
    clauses = []
    flags = [pool.id() for i in range(39)]
    words = [[pool.id() for h in range(39)] for i in range(24)]
    shared = {}

    def at_most_one(options):
        clauses.extend([-a,-b] for a,b in combinations(options,2))

    if align:
        for i,word in enumerate(words):
            if i not in retained:
                continue
            j = i+2*(i>=gap)
            for cell in ((0,j),(0,30+j),(1,i),(1,35+i)):
                shared[cell] = word
            at_most_one(word)
    for p,row in enumerate(rows):
        options = {}
        snapshots = []
        deck = list(range(83))
        for i,eye in enumerate(row):
            live = set(deck[:39])
            options[eye] = options.get(eye,live)&live
            snapshots.append(deck[:39])
            bit = bits[p]>>i&1
            for _ in range(39):
                deck.insert(0,deck.pop())
            if bit:
                deck[39:] = deck[39:][::-1]
        by_slot = [[] for _ in range(83)]
        for eye,entries in options.items():
            possible = []
            for entry in sorted(entries):
                use = pool.id()
                possible.append(use)
                by_slot[entry].append(use)
                for i,card in enumerate(row):
                    if card!=eye:
                        continue
                    head = snapshots[i].index(entry)
                    if classes:
                        clauses.append([-use,flags[head] if bits[p]>>i&1 else -flags[head]])
                    if (p,i) in shared:
                        clauses.append([-use,shared[p,i][head]])
            clauses.append(possible)
            at_most_one(possible)
        for options in by_slot:
            at_most_one(options)
    with Glucose4(bootstrap_with=clauses) as solver:
        return solver.solve()


def replay(rows,bits,gap,key):
    decks,classes = key
    heads = []
    for p,(row,reset) in enumerate(zip(rows,decks)):
        assert sorted(reset)==list(range(83))
        position = {eye:i for i,eye in enumerate(reset)}
        seq = []
        for t,eye in enumerate(row):
            head = position[eye]
            assert head<39 and classes[head]==(bits[p]>>t&1)
            seq.append(head)
            for card,slot in position.items():
                p0 = (slot+39)%83
                position[card] = 121-p0 if classes[head] and p0>=39 else p0
        heads.append(seq)
    for i in range(24):
        j = i+2*(i>=gap)
        assert heads[0][j]==heads[0][30+j]==heads[1][i]==heads[1][35+i]


rows = [raw["W1"][40:96],raw["E2"][45:104]]
continued = [raw["W1"][40:98],raw["E2"][45:106]]
for gap,record in data["cases"].items():
    gap = int(gap)
    case = record["result"]
    expected = [1]+[0]*6
    for weight in [1]*19+[2]+[4]*23:
        for c in range(6,weight-1,-1):
            expected[c] += expected[c-weight]
    assert [case["counts"][str(c)]["enumerated"] for c in range(7)]==expected
    assert len(case["wins"])==1 and case["wins"][0]["count"]==6
    witness = case["wins"][0]
    key = witness["key"]
    assert sha256(bytes(sum(key[0],[])+key[1])).hexdigest()==witness["key_hash"]
    replay(rows,witness["bits"],gap,key)
    assert allowed(rows,witness["bits"],gap)
    first,second = tail["results"][str(gap)]
    assert first["passed"]==4 and second["passed"]==0 and second["count"]==16
    chosen = first["key"]
    replay([r[:-1] for r in continued],chosen["bits"],gap,chosen["key"])
    summary = Counter()
    for a,b,c,d in product((0,1),repeat=4):
        x,y = witness["bits"]
        bits = [x|(a<<56)|(b<<57),y|(c<<59)|(d<<60)]
        assert not allowed(continued,bits,gap)
        summary["no_classes"] += allowed(continued,bits,gap,classes=False)
        summary["no_ties"] += allowed(continued,bits,gap,align=False)
    print(gap,"independent two-eye UNSAT cases 16; viable after relaxing:",dict(summary))
    x,y = witness["bits"]
    schedules = [(x|(a<<56),y|(c<<59)) for a,c in product((0,1),repeat=2)]

    def supports(indices):
        return any(allowed(continued,bits,gap,classes=False,retained=indices)
                   for bits in schedules)

    core = set(range(24))
    for d in range(24):
        if not supports(core-{d}):
            core.remove(d)
    assert not supports(core)
    assert all(supports(core-{d}) for d in core)
    assert core=={13}
    for bits in schedules:
        domains = []
        for p,(row,t) in enumerate(zip(continued,(15,13))):
            label = row[t]
            options = set(range(83))
            deck = list(range(83))
            for i,eye in enumerate(row):
                if i==t:
                    live = deck[:39]
                if eye==label:
                    options.intersection_update(deck[:39])
                deck = deck[-39:]+deck[:-39]
                if bits[p]>>i&1:
                    deck[39:] = deck[39:][::-1]
            domains.append({h for h,card in enumerate(live) if card in options})
        assert domains==[set(range(7,21)),set(range(6))|set(range(24,35))]
    print(gap,"inclusion-minimal tied offsets under fixed chronology:",sorted(core))
print("PASS: sparse schedule counts, physical keys, and fixed-schedule extension verdicts")

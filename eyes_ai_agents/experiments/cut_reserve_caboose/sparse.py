from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,SHIFT = 83,39,39
CAP = 6


def groups(gap):
    return [((0,d+2*(d>=gap)),(0,30+d+2*(d>=gap)),(1,d),(1,35+d))
            for d in range(24)]


def schedules(rows,ties):
    occupied = {cell for group in ties for cell in group}
    blocks = ties+[((p,t),) for p,row in enumerate(rows) for t in range(len(row))
                   if (p,t) not in occupied]
    costs = [sum(t<len(rows[p])-1 for p,t in block) for block in blocks]
    bits = [0,0]

    def visit(start,count):
        yield tuple(bits),count
        for j in range(start,len(blocks)):
            if count+costs[j]>CAP:
                continue
            for p,t in blocks[j]:
                bits[p] ^= 1<<t
            yield from visit(j+1,count+costs[j])
            for p,t in blocks[j]:
                bits[p] ^= 1<<t

    return visit(0,0)


def options(row,bits):
    deck = list(range(N))
    masks = {}
    positions = []
    for t,eye in enumerate(row):
        live = sum(1<<i for i in deck[:K])
        masks[eye] = masks.get(eye,live)&live
        if not masks[eye]:
            return None
        positions.append({origin:head for head,origin in enumerate(deck[:K])})
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if bits>>t&1:
            deck[K:] = reversed(deck[K:])
    return masks,positions


def exact(rows,bits,ties,choices):
    formula = CNF()
    pool = IDPool()
    classes = [pool.id() for _ in range(K)]
    aliases = {cell:i for i,group in enumerate(ties) for cell in group}
    shared = [[pool.id() for _ in range(K)] for _ in ties]

    def distinct(lits):
        if len(lits)>1:
            formula.extend(CardEnc.atmost(lits,vpool=pool,encoding=EncType.seqcounter).clauses)

    for word in shared:
        distinct(word)
    variables = []
    for p,(row,(masks,positions)) in enumerate(zip(rows,choices)):
        times = {eye:[t for t,x in enumerate(row) if x==eye] for eye in masks}
        by_slot = [[] for _ in range(N)]
        placed = {}
        for eye,mask in masks.items():
            placed[eye] = {}
            for entry in range(N):
                if not mask>>entry&1:
                    continue
                v = pool.id()
                placed[eye][entry] = v
                by_slot[entry].append(v)
                for t in times[eye]:
                    head = positions[t][entry]
                    formula.append([-v,classes[head] if bits[p]>>t&1 else -classes[head]])
                    index = aliases.get((p,t))
                    if index is not None:
                        formula.append([-v,shared[index][head]])
            alternatives = list(placed[eye].values())
            formula.append(alternatives)
            distinct(alternatives)
        for alternatives in by_slot:
            distinct(alternatives)
        variables.append(placed)
    with Cadical195(bootstrap_with=formula.clauses) as solver:
        if not solver.solve():
            return None
        active = {x for x in solver.get_model() if x>0}
    resets = []
    for entry in variables:
        used = {slot:eye for eye,positions in entry.items() for slot,v in positions.items() if v in active}
        spare = iter(sorted(set(range(N))-entry.keys()))
        resets.append([used[i] if i in used else next(spare) for i in range(N)])
    key = [resets,[int(v in active) for v in classes]]
    assert replay(rows,bits,ties,key)
    return key


def replay(rows,bits,ties,key):
    resets,classes = key
    heads = []
    for p,(row,reset) in enumerate(zip(rows,resets)):
        deck = reset.copy()
        output = []
        for t,eye in enumerate(row):
            head = deck.index(eye)
            assert head<K and classes[head]==(bits[p]>>t&1)
            output.append(head)
            for _ in range(SHIFT):
                deck.insert(0,deck.pop())
            if classes[head]:
                deck[K:] = deck[K:][::-1]
        heads.append(output)
    return all(len({heads[p][t] for p,t in group})==1 for group in ties)


def plant(gap):
    rng = Random(566+gap)
    word = rng.choices(range(K-1),k=24)
    inserts = [word[:gap]+rng.choices(range(K-1),k=2)+word[gap:] for _ in range(2)]
    w = inserts[0]+[K-1]+rng.choices(range(K-1),k=3)+inserts[1]
    e = word+rng.choices(range(K-1),k=5)+[K-1]+rng.choices(range(K-1),k=5)+word
    rows = []
    bits = []
    resets = [rng.sample(range(N),N) for _ in range(2)]
    for seq,deck in zip((w,e),resets):
        deck = deck.copy()
        row = []
        schedule = 0
        for t,head in enumerate(seq):
            row.append(deck[head])
            deck = deck[-SHIFT:]+deck[:-SHIFT]
            if head==K-1:
                deck[K:] = deck[K:][::-1]
                schedule |= 1<<t
        rows.append(row)
        bits.append(schedule)
    choices = [options(row,mask) for row,mask in zip(rows,bits)]
    assert all(choices) and exact(rows,bits,groups(gap),choices) is not None
    return sha256(bytes(sum(resets,[])+[0]*(K-1)+[1])).hexdigest()


def scan(rows,gap,windows):
    tables = Counter()
    window_masks = [[((1<<b)-1)^((1<<a)-1) for a,b in record["intervals"]] for record in windows]

    @lru_cache(maxsize=512)
    def domains(panel,bits):
        return options(rows[panel],bits)

    wins = []
    ties = groups(gap)
    for bits,count in schedules(rows,ties):
        tables[count,"enumerated"] += 1
        if not all(all(mask&value for mask in intervals) for value,intervals in zip(bits,window_masks)):
            continue
        tables[count,"intervals"] += 1
        a = domains(0,bits[0])
        if a is None:
            continue
        b = domains(1,bits[1])
        if b is None:
            continue
        tables[count,"single_card"] += 1
        key = exact(rows,bits,ties,(a,b))
        if key:
            tables[count,"physical"] += 1
            wins.append(dict(bits=bits,count=count,key=key,
                             key_hash=sha256(bytes(sum(key[0],[])+key[1])).hexdigest()))
    counts = {c:{name:tables[c,name] for name in ("enumerated","intervals","single_card","physical")}
              for c in range(CAP+1)}
    return dict(counts=counts,wins=wins)


if __name__=="__main__":
    source = ROOT/"data/corpus.json"
    interval_source = HERE/"rotation_result.json"
    windows = json.loads(interval_source.read_bytes())["local"]
    raw = json.loads(source.read_bytes())["full"]
    assert sum(map(len,raw.values()))==1036
    tails = [raw["W1"][40:],raw["E2"][45:]]
    rows = [tails[0][:56],tails[1][:59]]
    assert options([0,0],0) is None and options([0,0],1) is None
    cases = {}
    for gap in (11,12):
        digest = plant(gap)
        result = scan(rows,gap,windows)
        for witness in result["wins"]:
            lengths = []
            resets,classes = witness["key"]
            for row,deck in zip(tails,resets):
                deck = deck.copy()
                for t,eye in enumerate(row):
                    head = deck.index(eye)
                    if head>=K:
                        break
                    deck = deck[-SHIFT:]+deck[:-SHIFT]
                    if classes[head]:
                        deck[K:] = deck[K:][::-1]
                else:
                    t = len(row)
                lengths.append(t)
            witness["frozen_lengths"] = lengths
        cases[gap] = dict(result=result,plant_hash=digest)
        print(gap,result["counts"],flush=True)
    paths = (source,interval_source,HERE/"SPARSE_PLAN.md",Path(__file__))
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"sparse_result.json").write_text(json.dumps(dict(cases=cases,hashes=hashes),
                                                  indent=2)+"\n")

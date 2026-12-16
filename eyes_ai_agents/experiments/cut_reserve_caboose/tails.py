from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path

from sparse import HERE, ROOT, K, SHIFT, exact, groups, options

source = ROOT/"data/corpus.json"
parent = HERE/"sparse_result.json"
record = json.loads(parent.read_bytes())["cases"]
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
full = [raw["W1"][40:],raw["E2"][45:]]
widths = (56,59)
baseline = [record[str(g)]["result"]["wins"][0]["bits"] for g in (11,12)]
assert baseline[0]==baseline[1]
assert all(len(case["result"]["wins"])==1 for case in record.values())


def enumerate_bits(rows,old):
    active = [(p,t) for p,row in enumerate(rows) for t in range(widths[p],len(row)-1)]
    terminal = [(p,len(row)-1) for p,row in enumerate(rows) if len(row)>widths[p]]
    for count in range(min(2,len(active))+1):
        for positions in combinations(active,count):
            bits = old.copy()
            for p,t in positions:
                bits[p] |= 1<<t
            for pattern in product((0,1),repeat=len(terminal)):
                final = bits.copy()
                for (p,t),b in zip(terminal,pattern):
                    final[p] |= b<<t
                yield final,count


def scan(rows,gap,old):
    candidate = None
    count = domain = passed = 0
    for bits,added in enumerate_bits(rows,old):
        count += 1
        placement = [options(r,b) for r,b in zip(rows,bits)]
        if not all(placement):
            continue
        domain += 1
        key = exact(rows,bits,groups(gap),placement)
        if key:
            passed += 1
            if candidate is None:
                candidate = dict(bits=bits,added=added,key=key,
                    key_hash=sha256(bytes(sum(key[0],[])+key[1])).hexdigest())
    return dict(lengths=list(map(len,rows)),count=count,domain=domain,passed=passed,key=candidate)


def replay_tail(row,deck,classes):
    deck = deck.copy()
    for t,eye in enumerate(row):
        h = deck.index(eye)
        if h>=K:
            return t
        deck = deck[-SHIFT:]+deck[:-SHIFT]
        if classes[h]:
            deck[K:] = deck[K:][::-1]
    return len(row)


results = {}
for gap in (11,12):
    history = []
    last = None
    for depth in range(1,1+max(len(r)-w for r,w in zip(full,widths))):
        rows = [r[:w+depth] for r,w in zip(full,widths)]
        result = scan(rows,gap,baseline[0])
        history.append(result)
        print(gap,depth,result["count"],result["domain"],result["passed"],flush=True)
        if not result["passed"]:
            break
        last = result
    if last is not None:
        resets,classes = last["key"]["key"]
        last["key"]["frozen_lengths"] = [replay_tail(r,deck,classes)
                                           for r,deck in zip(full,resets)]
    results[gap] = history
paths = (source,parent,HERE/"TAIL_PLAN.md",HERE/"sparse.py",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"tail_result.json").write_text(json.dumps(dict(results=results,hashes=hashes),
                                               indent=2)+"\n")

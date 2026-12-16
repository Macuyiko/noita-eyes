from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Glucose4

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"repeat_policy_result.json").read_bytes())
for path,digest in result["hashes"].items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
raw = json.loads((root/"data/corpus.json").read_bytes())["full"]
rows = [raw["W1"][25:98],raw["E2"][25:106]]
offsets = (0,1,2,4,5,7,8,10,12,17)


def groups(a,b):
    return [((0,15+d+2*(d>=a)),(0,45+d+2*(d>=b)),(1,20+d),(1,55+d)) for d in offsets]


assert all(groups(a,b)==groups(11,11) for a in (11,12) for b in (11,12))
ties = {cell:i for i,group in enumerate(groups(11,11)) for cell in group}


def prefix_formula(words,classes=True,injective=True,aligned=True):
    pool = IDPool()
    cnf = CNF()
    labels = [pool.id() for _ in range(39)]
    shared = [[pool.id() for _ in range(39)] for _ in offsets]

    def at_most_one(lits):
        if len(lits)>1:
            cnf.extend(CardEnc.atmost(lits,vpool=pool,encoding=EncType.seqcounter).clauses)

    for group in shared:
        at_most_one(group)
    visits = defaultdict(list)
    slots = {}
    for p,(row,word) in enumerate(zip(rows,words)):
        deck = list(range(83))
        for t,eye in enumerate(row):
            heads = {s:i for i,s in enumerate(deck[:39])}
            visits[eye].append((p,t,heads))
            slots[eye] = slots.get(eye,set(heads))&heads.keys()
            for _ in range(39):
                deck.insert(0,deck.pop())
            if word>>t&1:
                deck[39:] = deck[39:][::-1]
    by_slot = defaultdict(list)
    for eye,domain in slots.items():
        possibilities = []
        for slot in sorted(domain):
            conditions = []
            for p,t,heads in visits[eye]:
                h = heads[slot]
                if classes:
                    conditions.append(labels[h] if words[p]>>t&1 else -labels[h])
                if aligned and (p,t) in ties:
                    conditions.append(shared[ties[p,t]][h])
            unique = set(conditions)
            if any(-v in unique for v in unique):
                continue
            var = pool.id()
            possibilities.append(var)
            by_slot[slot].append(var)
            cnf.extend([-var,v] for v in sorted(unique))
        cnf.append(possibilities)
        at_most_one(possibilities)
    if injective:
        for lits in by_slot.values():
            at_most_one(lits)
    return cnf


cases = next(iter(result["exact"].values()))
assert cases["candidates"]==256
assert len(cases["trials"])==256 or "key" in cases["trials"][-1]["case"]
counts = {label:Counter() for label in ("full","free_classes","shared_slots","untied")}
for item in cases["trials"]:
    words = item["words"]
    for label,settings in (("full",{}),("free_classes",{"classes":False}),
                           ("shared_slots",{"injective":False}),("untied",{"aligned":False})):
        model = prefix_formula(words,**settings)
        with Glucose4(bootstrap_with=model.clauses) as solver:
            solver.conf_budget(12_000)
            answer = solver.solve_limited()
            status = "SAT" if answer is True else "UNSAT" if answer is False else "UNKNOWN"
        counts[label][status] += 1
print("Independent fixed-prefix verdicts:",counts)
paths = (root/"data/corpus.json",here/"repeat_policy_result.json",Path(__file__))
hashes = {str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"repeat_policy_audit_result.json").write_text(json.dumps(dict(counts=counts,hashes=hashes),
                                                                 indent=2)+"\n")

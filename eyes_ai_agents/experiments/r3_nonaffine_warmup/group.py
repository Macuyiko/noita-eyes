"""Construct small cycle certificates for unrestricted warm-up reachability."""

import hashlib
import json
import math
from pathlib import Path

from audit import definition
from run import NAMES, P, trigger

HERE = Path(__file__).resolve().parent

# Each entry is a short word in the stride-free trigger B and unit rotation R.
# raise the word to the listed power to leave one 2- or 3-cycle.
CERTIFICATES = {
    "SWAP01": (("B",),1),
    "REV27": (("B",26,"B",-26),2),
    "REV37": (("B",36,"B",-36),2),
    "REV_TAIL": (("B",41,"B",-41),2),
    "FARO82": (("B",15,"B",-15),380),
    "MONGEAN": (("B",2,"B",-2),2006),
    "INV83": ((9,"B"),4),
}


def compose(a,b):
    return [a[i] for i in b]


def cycles(mapping):
    unseen = set(range(P))
    out = []
    while unseen:
        orbit = []
        current = min(unseen)
        while current in unseen:
            orbit.append(current)
            unseen.remove(current)
            current = mapping[current]
        out.append(orbit)
    return out


def power(word,m):
    result = list(range(P))
    while m:
        if m%2:
            result = compose(result,word)
        word = compose(word,word)
        m //= 2
    return result


def connected(cycle):
    edges = [{(u+i)%P for u in cycle} for i in range(P)]
    used = set(edges[0])
    while True:
        nxt = used.union(*(e for e in edges if used&e))
        if nxt == used:
            return len(used) == P
        used = nxt


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    exact = {}
    identity = list(range(P))
    for name in NAMES:
        base = definition(name,0)
        for s in range(P):
            move = trigger(name,s)
            cut = [(a+s)%P for a in range(P)]
            assert move == definition(name,s)
            assert move in (base,compose(base,cut),compose(cut,base))
        machine,exponent = CERTIFICATES[name]
        result = identity
        for token in machine:
            step = base if token == "B" else [(i+token)%P for i in identity]
            result = compose(result,step)
        proof = [c for c in cycles(power(result,exponent)) if len(c)>1]
        assert len(proof)==1 and len(proof[0]) in (2,3) and connected(proof[0])
        odd = (P-len(cycles(base)))%2
        assert len(proof[0]) != 2 or odd
        exact[name] = dict(word=list(machine),power=exponent,cycle=proof[0],trigger_is_odd=bool(odd),
                           group="S83" if odd else "A83",order=str(math.factorial(P)//(1 if odd else 2)))
    hashes = {p.name:digest(p) for p in (HERE/"GROUP_PLAN.md",HERE/"run.py",HERE/"audit.py",Path(__file__))}
    receipt = dict(status="PASS",families=exact,formula_checks=P*len(NAMES),hashes=hashes)
    (HERE/"group.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print({n:(r["group"],r["cycle"]) for n,r in exact.items()},flush=True)


if __name__ == "__main__":
    main()

"""Enumerate first-trigger events before the trigger permutation matters."""

import hashlib
import json
import random
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
CLOCK = HERE.parent/"r3_opening_clock/result.json"
TIES = (("E1","W1",50),("E4","E5",44))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def match(domains,n):
    choices = {}
    for label in sorted(domains,key=lambda c:(len(domains[c]),c)):
        seen_labels,seen_slots = set(),set()

        def add(c):
            seen_labels.add(c)
            for slot in sorted(domains[c]-seen_slots):
                if slot in seen_slots:
                    continue
                seen_slots.add(slot)
                if slot not in choices or add(choices[slot]):
                    choices[slot] = c
                    return True
            return False

        if not add(label):
            assert len(seen_slots) < len(seen_labels)
            return None,[sorted(seen_labels),sorted(seen_slots)]
    return [choices.get(i,-1) for i in range(n)],None


def demands(rows,n,k,s,t,trigger):
    domains = {}
    for i in range(1,t+1):
        delta = (i-1)*s
        ordinary = {(delta+h)%n for h in range(1,k)}
        for row in rows.values():
            c = row[i]
            legal = {delta%n} if c == trigger and i == t else ordinary
            domains[c] = domains.get(c,set(range(n))) & legal
    return domains


def test(rows,n,k,s,t):
    output = []
    for c in sorted({row[t] for row in rows.values()}):
        deck,hall = match(demands(rows,n,k,s,t,c),n)
        exposed = [p for p,r in rows.items() if r[t] == c]
        violations = [[a,b] for a,b,stop in TIES if t < stop and a in rows and b in rows
                      and ((a in exposed) != (b in exposed))]
        output.append(dict(t=t,code=c,triggering=exposed,violations=violations,matching=deck,hall=hall))
    return output


def calibrate(n,k,s,rows,seed):
    rng = random.Random(seed)
    deck = rng.sample(range(n),n)
    t = 1 if n == 7 else 6
    ordinary_count = t-1
    tapes = {name:[rng.randrange(1,k) for _ in range(ordinary_count)]
             for name in rows}
    active = set(list(rows)[::2])
    for name in rows:
        tapes[name].append(0 if name in active else rng.randrange(1,k))
    encoded = {name:[rng.randrange(n)]+[deck[(h+i*s)%n] for i,h in enumerate(row)]
               for name,row in tapes.items()}
    controls = test(encoded,n,k,s,t)
    first = next(d for d in controls if d["code"] == deck[(t-1)*s%n])
    assert first["matching"] and set(first["triggering"]) == active
    return dict(rows=encoded,deck=deck,tapes=tapes,n=n,k=k,s=s,t=t,results=controls)


def tiny():
    result = []
    for i in range(12):
        a = calibrate(7,3,3,{"A":[],"B":[],"C":[]},115610+i)
        rows = a["rows"]
        for record in a["results"]:
            exists = False
            for q in permutations(range(7)):
                if all(row[1] in (q[:1] if row[1] == record["code"] else q[1:3]) for row in rows.values()):
                    exists = True
                    break
            assert exists == bool(record["matching"])
        result.append(a)
    return result


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = {name:raw["full"][name] for name in raw["names"]}
    assert sum(map(len,rows.values())) == 1036
    baseline = json.loads(CLOCK.read_bytes())["clock"]
    target = {}
    for width,groups in baseline.items():
        candidates = {}
        for s,tested in groups["joint"].items():
            tried = [event for t in range(1,tested["stop"]+1) for event in test(rows,83,int(width),int(s),t)]
            candidates[s] = tried
        target[width] = candidates
        physical = [d for group in candidates.values() for d in group if d["matching"]]
        tied = [d for d in physical if not d["violations"]]
        print(width,sum(map(len,candidates.values())),len(physical),len(tied),
              sorted({d["t"] for d in tied}),sorted({d["code"] for d in tied}),flush=True)
    source = (CORPUS,CLOCK,Path(__file__),HERE/"PLAN.md")
    payload = dict(target=target,tiny=tiny(),larger=[calibrate(83,k,s,rows,115600+i)
                   for i,(k,s) in enumerate(((27,29),(37,37)))],
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()

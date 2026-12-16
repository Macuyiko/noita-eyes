"""Independently certify the minimized rules and scheduled-search examples."""

import importlib.util
import json
import random
from collections import Counter,defaultdict
from itertools import permutations,product
from pathlib import Path

from learn import CORPUS, HERE, ROOT, TRANSPORT, digest, subset
from search import Engine, MODES


SPEC = importlib.util.spec_from_file_location("independent_slot_projector",TRANSPORT/"audit.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def canonical(seq):
    return tuple(seq.index(c) for c in seq)


def certified_cores(rows, learned, local):
    c = Counter()
    for rule in learned["rules"]:
        cut = rule["cut"]
        text = [rows[p][:cut+1] for p in rule["panels"]]
        route = [(t,1<<p) for p,marks in enumerate(rule["flags"]) for t in marks]
        yes,checked = checker.closed(text,route,83,rule["k"],rule["s"],rule["land"])
        assert yes
        c["cores"] += 1
        c["landing_checks"] += checked
    for k,s,land,p,start,cut,flags,refs in local["applied"]:
        sig = canonical(rows[p][start:cut+1])
        for ref in refs:
            saved = local["local"][str(ref)]
            source = saved["pattern"]
            assert sig == canonical(source)
            assert flags == [start+t-1 for t in saved["heads"]]
        text = [[0,*rows[p][start:cut+1]]]
        yes,checked = checker.closed(text,[(t-start+1,1) for t in flags],83,k,s,land)
        assert yes
        c["portable_windows"] += 1
        c["landing_checks"] += checked
    return c


def orbit_rules(rows):
    found = set()
    for p,row in enumerate(rows):
        for gap in range(1,len(row)//2+1):
            failures = {}
            for start in range(1,len(row)-2*gap):
                seen = {}
                labels = row[start::gap]
                period = None
                for i,label in enumerate(labels):
                    if period is None:
                        prior = seen.get(label)
                        if prior and prior != 0:
                            failures[start] = start+i*gap
                            break
                        if prior == 0:
                            period = i
                        else:
                            seen[label] = i
                    elif label != labels[i%period]:
                        failures[start] = start+i*gap
                        break
            found.update((p,a,b,gap) for a,b in failures.items() if failures.get(a+gap,len(row))>b)
    return found


def reference_returns(rows,k,s):
    found = set()
    n = 83
    for p,row in enumerate(rows):
        origins = defaultdict(list)
        for i in range(1,len(row)):
            origins[row[i]].append(i)
        for a in range(1,len(row)):
            for x in origins[row[a]]:
                if x<=a+2:
                    continue
                for b in range(a+1,x):
                    c = b+(b-a)
                    if c<=x or c>=len(row):
                        continue
                    left = set(range(1,k))
                    for _ in range(x-b-1):
                        left = {(head+s)%n for head in left}
                    for y in origins[row[b]]:
                        if y<=c:
                            continue
                        right = set(range(1,k))
                        for _ in range(y-c-1):
                            right = {(head+s)%n for head in right}
                        if left.isdisjoint(right):
                            found.add((p,a,b,c,y))
    return found


def physical_schedule(rows,q,g,k,s):
    outputs = defaultdict(int)
    for p,row in enumerate(rows):
        deck = q
        for t,c in enumerate(row[1:],1):
            h = deck.index(c)
            if h >= k:
                return None
            if h:
                deck = deck[s:]+deck[:s]
            else:
                outputs[t] |= 1<<p
                deck = tuple(deck[i] for i in g)
    return tuple(sorted(outputs.items()))


def miniature():
    rng = random.Random(117400)
    deck = list(permutations(range(5)))
    maps = [g for g in deck if g.index(0)>=2]
    physical = 0
    for i in range(8):
        n,k,s = 5,2,2+i%2
        q,g = rng.choice(deck),rng.choice(maps)
        rows = []
        for tape in ((1,0,1,0,1),(1,1,0,1,0)):
            cards = q
            row = [0]
            for head in tape:
                row.append(cards[head])
                cards = cards[s:]+cards[:s] if head else tuple(cards[h] for h in g)
            rows.append(row)
        if i%3==1:
            rows[1][-1] = (rows[1][-1]+1)%n
        # Apply a global relabeling to half the inputs.
        if i%2:
            names = rng.sample(range(n),n)
            rows = [[names[c] for c in row] for row in rows]
        valid = defaultdict(int)
        for q,g in product(deck,maps):
            plan = physical_schedule(rows,q,g,k,s)
            if plan is not None:
                valid[plan] |= 1<<g.index(0)
            physical += 1
        retained = []
        for mode in ("cohort","transport"):
            engine = Engine(rows,n,k,s,30,50000)
            raw = engine.explore(28,mode,{},collect=True,every=1,first_check=2)
            assert not raw["stop"]
            by_flags = {}
            for d,events in raw["schedules"]:
                flags = defaultdict(int)
                for t,p in events:
                    flags[t] |= p
                key = tuple(sorted(flags.items()))
                by_flags[key] = by_flags.get(key,0) | d
            found = {flags:by_flags.get(flags,0) & mask for flags,mask in valid.items()}
            assert dict(valid) == found
            retained.append(found)
        assert retained[0] == retained[1]
    return physical


def main():
    inputs = {tag:HERE/f"{tag}.json" for tag in ("learned","local","search","orbit","returns")}
    docs = {tag:json.loads(p.read_bytes()) for tag,p in inputs.items()}
    for d in docs.values():
        assert all(digest(ROOT/p)==h for p,h in d["hashes"].items())
    raw = json.loads(CORPUS.read_bytes())
    rows = [raw["full"][n] for n in raw["names"]]
    assert sum(map(len,rows)) == 1036
    final = certified_cores(rows,docs["learned"],docs["local"])
    assert orbit_rules(rows)==set(map(tuple,docs["orbit"]["clauses"]))
    source = json.loads((TRANSPORT/"result.json").read_bytes())["controls"]
    for width,stride in (key.split("_") for key in docs["returns"]["settings"]):
        q = reference_returns(rows,int(width),int(stride))
        assert len(q)==docs["returns"]["settings"][f"{width}_{stride}"]["total"]
        final["return_certificates"] += len(q)
    for name,entry in docs["search"]["tasks"].items():
        chosen = rows if entry["target"] else source[int(name[-1])]["rows"]
        assert set(entry["outcomes"]) == set(MODES)
        for mode,out in entry["outcomes"].items():
            assert out["nodes"]<=60000
            if not out["schedules"]:
                assert out["stop"] in {"time","nodes"}
            if out["example"]:
                t,landing,route = out["example"]
                yes,_ = checker.closed([r[:t+1] for r in chosen],route,83,entry["k"],entry["s"],landing)
                assert yes
                final["search_exclusions_replayed"] += 1
    for f in source:
        marks = [{t for t,h in enumerate(tape,1) if h==0} for tape in f["tapes"]]
        for p,a,b,gap in orbit_rules(f["rows"]):
            assert {t for t in marks[p] if a<=t<=b} != set(range(a,b+1,gap))
        for p,a,b,c,y in reference_returns(f["rows"],f["k"],f["s"]):
            assert {t for t in marks[p] if a<=t<=y}!={a,b,c}
    evidence = dict(status="PASS",code_sha256=digest(Path(__file__)),inputs={k:digest(v) for k,v in inputs.items()},
                    audit=final,tiny_keys=miniature(),orbit_clauses=len(docs["orbit"]["clauses"]))
    (HERE/"audit.json").write_text(json.dumps(evidence,indent=2),encoding="utf-8")
    print(evidence,flush=True)


if __name__ == "__main__":
    main()

"""Verify every first-trigger candidate by literal clock advancement."""

import hashlib
import json
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def oracle(rows,k,s,t,c,n):
    slots = list(range(n))
    domains = {a:set(range(n)) for a in range(n)}
    for i in range(1,t+1):
        for row in rows.values():
            a = row[i]
            allowed = slots[:1] if a == c and i == t else slots[1:k]
            domains[a].intersection_update(allowed)
        slots = slots[s:]+slots[:s]
    return domains


def checks(rows,n,k,s,t,record):
    c = record["code"]
    assert t == record["t"] and record["triggering"] == [p for p,row in rows.items() if row[t] == c]
    flags = {p:row[t] == c for p,row in rows.items()}
    ties = [list(pair) for pair,stop in ((("E1","W1"),50),(("E4","E5"),44))
            if all(p in flags for p in pair) and t < stop and flags[pair[0]] != flags[pair[1]]]
    assert record["violations"] == ties
    dom = oracle(rows,k,s,t,c,n)
    if q := record["matching"]:
        used = [j for j in q if j >= 0]
        assert len(used) == len(set(used)) and len(q) == n
        assert set(used) == {a for row in rows.values() for a in row[1:t+1]}
        assert all(i in dom[a] for i,a in enumerate(q) if a >= 0)
        assert record["hall"] is None
    else:
        labels,slots = map(set,record["hall"])
        assert slots == set.union(*(dom[a] for a in labels))
        assert len(slots) < len(labels)
    return dom


def main():
    raw = (HERE/"result.json").read_bytes()
    result = json.loads(raw)
    for p,h in result["hashes"].items():
        assert sha((ROOT/p).read_bytes()) == h
    data = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = {p:data["full"][p] for p in data["names"]}
    prior = json.loads((HERE.parent/"r3_opening_clock/result.json").read_bytes())["clock"]
    count = tested = 0
    report = {}
    for size,group in result["target"].items():
        k = int(size)
        assert set(group) == set(prior[size]["joint"])
        profiles = {}
        for s,items in group.items():
            tmax = prior[size]["joint"][s]["stop"]
            expected = [(t,a) for t in range(1,tmax+1) for a in sorted({r[t] for r in rows.values()})]
            assert expected == [(r["t"],r["code"]) for r in items]
            for r in items:
                t = r["t"]
                checks(rows,83,k,int(s),t,r)
                count += 1
                if r["matching"]:
                    profiles.setdefault(t,set()).add(r["code"])
        report[size] = {i:sorted(j) for i,j in sorted(profiles.items())}
    for control in result["tiny"]+result["larger"]:
        c = control
        n,k,s,t = (c[a] for a in ("n","k","s","t"))
        d = c["deck"]
        for panel,row in c["rows"].items():
            state = d.copy()
            for i,head in enumerate(c["tapes"][panel],1):
                assert row[i] == state[head] and (head != 0 or i == t)
                state = state[s:]+state[:s]
        for r in c["results"]:
            dom = checks(c["rows"],n,k,s,t,r)
            if n == 7:
                literal = [q for q in permutations(range(n)) if all(j in dom[a] for j,a in enumerate(q))]
                assert bool(literal) == bool(r["matching"])
                tested += 5040
    audit = dict(status="PASS",result_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
                 audited_events=count,tiny_decks=tested,possible=report)
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit)


if __name__ == "__main__":
    main()

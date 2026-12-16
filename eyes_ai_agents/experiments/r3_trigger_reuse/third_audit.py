"""Verify third-event horizons using explicit landing trials and tuples."""

import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path

from audit import HERE, ROOT, completes, digest, reconstruct


def explicit(rows, n, k, s, record):
    t,c,u,a,b = record[:5]
    frame, arcs = reconstruct(rows,n,k,s,(t,c),(u,a,b))
    active = []
    for row in rows:
        h = (t,) if t < len(row) and row[t] == c else ()
        if u < len(row) and row[u] == (b if h else a):
            h = (*h,u)
        active.append(h)
    accepted = []
    end = max(map(len,rows))
    for d in range(k,n):
        deck = {h: {c: xs.copy() for c,xs in f.items()} for h,f in frame.items()}
        for h,(_,_,card) in arcs.items():
            deck[h][card].intersection_update({d})
        if not all(completes(f) for f in deck.values()):
            continue
        found = []
        for j in range(u+1,end):
            possibilities = []
            carry = {}
            for h,f in deck.items():
                present = {row[j] for row,which in zip(rows,active,strict=True) if which == h and j < len(row)}
                elapsed = j - (h[-1]+1 if h else 1)
                wheel = list(range(n))
                for _ in range(elapsed):
                    wheel = wheel[s:] + wheel[:s]
                ordinary = set(wheel[1:k])
                modes = []
                for flag in (None,*present):
                    compared = f.copy()
                    for c2 in present:
                        places = {wheel[0]} if c2 == flag else ordinary
                        compared[c2] = compared.get(c2,places) & places
                    if completes(compared):
                        modes.append(flag)
                        if flag is None:
                            carry[h] = compared
                possibilities.append(modes)
            if any(any(x is not None for x in choice) for choice in product(*possibilities)):
                found.append(j)
            if len(deck) != len(carry):
                break
            deck = carry
        else:
            j = end
        accepted.append((d,j,found))
    union = {}
    for d,_,found in accepted:
        for j in found:
            union[j] = union.get(j,0) | (1 << d)
    assert sorted(union.items()) == list(map(tuple,record[-1]))
    if u+1 < end:
        assert max((j for _,j,_ in accepted),default=u+1) == record[-2]


def physical(rows,root,g,s,k):
    frames = [root]*len(rows)
    outcome = []
    first = set()
    for j in range(1,max(map(len,rows))):
        triggering = {}
        for p,row in enumerate(rows):
            if j >= len(row):
                continue
            q = frames[p]
            h = q.index(row[j])
            if h >= k:
                return outcome
            if h == 0:
                triggering[p] = row[j]
                frames[p] = tuple(q[x] for x in g)
            else:
                frames[p] = q[s:] + q[:s]
        if triggering:
            if not outcome:
                first = set(triggering)
                outcome.extend([j,next(iter(triggering.values()))])
            elif len(outcome) == 2:
                a = {v for p,v in triggering.items() if p not in first}
                b = {v for p,v in triggering.items() if p in first}
                outcome.extend([j,next(iter(a),None),next(iter(b),None)])
            else:
                return [*outcome,j]
    return outcome


def main():
    path = HERE/"third.json"
    result = json.loads(path.read_bytes())
    assert all(digest(ROOT/p) == h for p,h in result["hashes"].items())
    data = json.loads((ROOT/"data/corpus.json").read_bytes())
    source = json.loads((HERE.parent/"r3_second_trigger/result.json").read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows)) == 1036
    receipt = {}
    for k,settings in result["target"].items():
        maximum = max(j for rs in settings.values() for r in rs for j,d in r[-1])
        extremes = 0
        checked = 0
        for s,rs in settings.items():
            assert [r[:5] for r in rs] == [[b["t"],b["label"],*e]
                for b in source["target"][k][s] for e in b["second_events"]]
            for i,r in enumerate(rs):
                longest = bool(r[-1] and r[-1][-1][0] == maximum)
                if i%251 == 0 or (longest and extremes < 4):
                    explicit(rows,83,int(k),int(s),r)
                    checked += 1
                    extremes += int(longest)
        flat = [r for rs in settings.values() for r in rs]
        receipt[k] = dict(checked=checked, extreme_checks=extremes, maximum=maximum,
                          max_second_only=max(r[-2] for r in flat)-1,
                          positions=Counter(j for r in flat for j,_ in r[-1]))
    tested = witnessed = small_branches = 0
    for name in ("tiny","plants"):
        for f, records in zip(source[name],result["controls"][name],strict=True):
            rows,k,n,s = (f[key] for key in ("rows","k","n","s"))
            if name == "tiny":
                keys = list(permutations(range(n)))
                pairs = product(keys, (g for g in keys if g.index(0) >= k))
                for r in records:
                    explicit(rows,n,k,s,r)
                    small_branches += 1
            else:
                pairs = [(tuple(f["root"]),f["g"])]
            index = {tuple(r[:5]):dict(r[-1]) for r in records}
            for q,g in pairs:
                tested += 1
                e = physical(rows,q,g,s,k)
                if len(e) == 6:
                    assert index[tuple(e[:5])][e[5]] & (1 << g.index(0))
                    witnessed += 1
                elif name == "plants":
                    raise AssertionError("no planted third event")
    audit = dict(status="PASS",result_sha256=digest(path),code_sha256=digest(Path(__file__)),
                 target=receipt, physical_keys=tested, witnessed=witnessed, tiny_branches=small_branches)
    (HERE/"third_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__ == "__main__":
    main()

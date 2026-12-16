"""Check excluded prefixes with an independent set-domain projector."""

import json
import random
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

from main import CORPUS, HERE, ROOT, bits, digest, propagate, tape_tree
from anchored import observations, panel_marks


def match(frame):
    held = {}
    for x in frame:
        paths = {x: None}
        front = [x]
        for card in front:
            vacant = frame[card] - held.keys()
            if vacant:
                slot = min(vacant)
                while slot is not None:
                    held[slot] = card
                    slot,card = paths[card] or (None,None)
                break
            for slot in frame[card]:
                other = held[slot]
                if other not in paths:
                    paths[other] = slot,card
                    front.append(other)
        else:
            return False
    return True


def rebuild(rows,route,n,k,s,initial):
    flags = panel_marks(rows,route)
    arrays = {():{}}
    used = {}
    base = list(range(n))
    for row,times in zip(rows,flags,strict=True):
        history = ()
        clock = base
        chosen = set(times)
        for t,c in enumerate(row[1:],1):
            definitely = t in chosen
            places = set(clock[:1] if definitely else clock[1:k])
            row_domains = arrays[history]
            row_domains[c] = row_domains.get(c,places) & places
            if definitely:
                dest = (*history,t)
                used.setdefault(dest,(history,clock[0]))
                placements = arrays.setdefault(dest,{})
                placements[c] = placements.get(c,set(initial)) & initial
                history,clock = dest,base
            else:
                clock = clock[s:]+clock[:s]
    for child in sorted(used,key=len,reverse=True):
        parent,_ = used[child]
        for c in arrays[child]:
            arrays[parent].setdefault(c,set(base))
    for h,constraints in observations(rows,flags,n,s).items():
        for a,b,off,*_ in constraints:
            for c in (a,b):
                arrays[h].setdefault(c,set(base))
    return arrays,used,observations(rows,flags,n,s)


def separate(rows,route,n,k,s,allowed):
    if not allowed:
        return False,set()
    full = set(range(n))
    charts,connections,relative = rebuild(rows,route,n,k,s,allowed)
    g = {i: full.copy() if i else set(allowed) for i in full}
    all_groups = [*charts.values(),g]
    for _ in range(35):
        size = sum(len(d) for frame in all_groups for d in frame.values())
        for frame in all_groups:
            fixed = [next(iter(x)) for x in frame.values() if len(x)==1]
            if len(fixed) != len(set(fixed)) or any(not d for d in frame.values()):
                return False,g[0]
            for d in frame.values():
                if len(d)>1:
                    d.difference_update(fixed)
        for f,rules in relative.items():
            d = charts[f]
            for x,y,delta,*_ in rules:
                d[x].intersection_update((p+delta)%n for p in d[y])
                d[y].intersection_update((p-delta)%n for p in d[x])
        for child in sorted(connections,key=len,reverse=True):
            source,offset = connections[child]
            old,new = charts[source],charts[child]
            for c,target in new.items():
                prefix = old[c]
                if prefix == target == full:
                    continue
                in_slots = {(x-offset)%n for x in prefix}
                surviving = {x for x in in_slots if g[x] & target}
                if not surviving:
                    return False,g[0]
                target.intersection_update(set().union(*(g[x] for x in surviving)))
                prefix.intersection_update((x+offset)%n for x in surviving)
                if len(surviving)==1:
                    g[next(iter(surviving))].intersection_update(target)
                if len(target)==1:
                    for x in full-surviving:
                        g[x].difference_update(target)
        if size == sum(len(d) for frame in all_groups for d in frame.values()):
            return all(match({c:d for c,d in f.items() if d != full}) for f in all_groups),g[0]
    return True,g[0]


def closed(rows,route,n,k,s,land):
    stay,d = separate(rows,route,n,k,s,set(bits(land)))
    if not stay:
        return True,0
    tested = 0
    for landing in sorted(d):
        tested += 1
        if separate(rows,route,n,k,s,{landing})[0]:
            return False,tested
    return True,tested


def physical(rows,route,q,g,s,k):
    marks = [set(x) for x in panel_marks(rows,route)]
    for p,row in enumerate(rows):
        d = q
        for t,c in enumerate(row[1:],1):
            i = d.index(c)
            if (i==0) != (t in marks[p]) or i >= k:
                return False
            d = d[s:]+d[:s] if i else tuple(d[x] for x in g)
    return True


def miniature():
    n,k = 5,2
    rng = random.Random(117300)
    original = list(permutations(range(n)))
    maps = [g for g in original if g.index(0)>=k]
    total = allowed = rejects = 0
    for i in range(12):
        s = 2+i%2
        q,g = rng.choice(original),rng.choice(maps)
        tapes = ((1,0,1,1,0),(1,1,0,0,1),(1,0,0,1,0))
        rows = []
        for tape in tapes:
            d = q
            row = [0]
            for head in tape:
                row.append(d[head])
                d = d[s:]+d[:s] if head else tuple(d[j] for j in g)
            rows.append(row)
        if i%2:
            rows[1][-1] = (rows[1][-1]+1)%n
        tree = tape_tree(tapes)
        real = {b.index(0) for a,b in product(original,maps) if physical(rows,tree,a,b,s,k)}
        total += len(original)*len(maps)
        test = propagate(rows,tree,n,k,s,((1<<n)-1)^((1<<k)-1))
        if test["status"] not in {"retained","cap"}:
            assert not real
        for landing in range(k,n):
            candidate = propagate(rows,tree,n,k,s,1<<landing)
            independently = separate(rows,tree,n,k,s,{landing})[0]
            if landing in real:
                assert candidate["status"] in {"retained","cap"} and independently
                allowed += 1
            else:
                rejects += candidate["status"] not in {"retained","cap"}
    assert allowed and rejects
    return dict(keys=total,possible_landing=allowed,projected_rejections=rejects)


def main():
    paths = {f:HERE/f"{f}.json" for f in ("result","landing","boundary")}
    raw = {k:json.loads(p.read_bytes()) for k,p in paths.items()}
    for receipt in raw.values():
        assert all(digest(ROOT/p) == h for p,h in receipt["hashes"].items())
    body = json.loads(CORPUS.read_bytes())
    eyes = [body["full"][p] for p in body["names"]]
    assert sum(map(len,eyes)) == 1036
    counts = Counter()
    positions = Counter()
    preceding = 0
    for head,out in raw["result"]["results"]:
        kind,i,k,s,land,route,_ = head
        if kind == "plant":
            f = raw["result"]["controls"][i]
            d = f["g"].index(0)
            assert physical(f["rows"],route,tuple(f["root"]),f["g"],s,k)
            assert separate(f["rows"],route,83,k,s,{d})[0]
            assert raw["landing"]["cases"][f"plant{i}"][str(d)]["status"] == "retained"
            counts["full_controls"] += 1
            continue
        boundary = raw["boundary"]["cases"][str(i)]
        cut = boundary["rejected_by"]
        short = [v[:cut+1] for v in eyes]
        schedule = [(t,p) for t,p in route if t <= cut]
        rejected,tried = closed(short,schedule,83,k,s,land)
        assert rejected,(i,cut)
        counts[out["status"]] += 1
        counts["independent_per_landing"] += tried
        positions[cut] += 1
        cut = boundary["last_open"]
        reduced = [v[:cut+1] for v in eyes]
        short_route = [(t,p) for t,p in route if t <= cut]
        landing,mode = boundary["tested"][str(cut)]["read"]
        preceding += int(separate(reduced,short_route,83,k,s,{landing})[0])
    trial = raw["landing"]["cases"]
    assert all(r["status"] not in {"retained","cap"} for t,entries in trial.items() if t.startswith("eyes")
               for r in entries.values())
    out = dict(status="PASS",code_sha256=digest(Path(__file__)),inputs={k:digest(p) for k,p in paths.items()},
               counts=counts,cutoffs=positions,preceding_prefixes_retained=preceding,tiny=miniature())
    (HERE/"audit.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(out,flush=True)


if __name__ == "__main__":
    main()

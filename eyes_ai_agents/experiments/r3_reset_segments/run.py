"""Exact trigger-mask segmentation when each trigger may reset the deck."""

import hashlib
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
PRIOR = HERE.parent/"r3_shape_recovery"


def fits(dom,n):
    if 0 in dom.values():
        return False
    owner = [-1]*n
    for c in sorted(dom,key=lambda x:(dom[x].bit_count(),x)):
        seen = 0

        def put(a):
            nonlocal seen
            free = dom[a]&~seen
            while free:
                first = free&-free
                free ^= first
                if not first&seen:
                    seen |= first
                    i = first.bit_length()-1
                    if owner[i] == -1 or put(owner[i]):
                        owner[i] = a
                        return True
            return False

        if not put(c):
            return False
    return True


def segments(columns,n,k,s):
    length = len(columns)
    full = (1<<n)-1
    start_mask = full ^ ((1<<k)-1)
    ordinary = [sum(1<<((s*t+h)%n) for h in range(1,k)) for t in range(n)]
    clocks = [-1]*(length+1)
    paths = [[] for _ in range(length+1)]
    reachable = {0}
    max_end = 0
    for start in range(length+1):
        if start not in reachable:
            continue
        dom = {columns[start-1][0]:start_mask} if start else {}
        clocks[start] = start
        for t in range(start,length):
            col = columns[t]
            phase = (t-start)%n
            choice = ordinary[phase]
            if len(col) == 1:
                c = col[0]
                trigger = dom | {c:dom.get(c,full)&(1<<((s*phase)%n))}
                if fits(trigger,n):
                    reachable.add(t+1)
                    paths[start].append(t+1)
                    max_end = max(max_end,t+1)
            for c in col:
                dom[c] = dom.get(c,full)&choice
            if not fits(dom,n):
                break
            clocks[start] = t+1
            max_end = max(max_end,t+1)
    return dict(horizon=max_end,clock_end=clocks,triggers=paths)


def summarize(graph,length):
    clocks,triggers = graph["clock_end"],graph["triggers"]
    assert length <= graph["horizon"]
    counts = [0]*(length+1)
    costs = [length+1]*(length+1)
    counts[0],costs[0] = 1,0
    paths = [[] for _ in counts]
    total = least = 0
    minimum = []
    cheapest = length+1
    reachable_end = [False]*(length+1)
    for start in range(length+1):
        if not counts[start]:
            continue
        if clocks[start] >= length:
            total += counts[start]
            if costs[start] < cheapest:
                cheapest = costs[start]
                minimum = paths[start]
        for end in triggers[start]:
            if end > length:
                break
            counts[end] += counts[start]
            if costs[start]+1 < costs[end]:
                costs[end] = costs[start]+1
                paths[end] = paths[start]+[end]
    possible = set()
    for start in range(length,-1,-1):
        if not counts[start]:
            continue
        good = [end for end in triggers[start] if end <= length and reachable_end[end]]
        if clocks[start] >= length or good:
            reachable_end[start] = True
            possible.update(good)
    assert reachable_end[0] and total
    return dict(schedules=total,min_triggers=cheapest,min_example=minimum,possible=sorted(possible))


def views(rows,a,b):
    return [sorted(set(c)) for c in zip(rows[a],rows[b])]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = {p:raw["full"][p][1:] for p in raw["names"]}
    assert sum(map(len,rows.values())) == 1027
    check = {("E1","W1"):49,("E4","E5"):43}
    report = {}
    for k in (27,37):
        valid = [s for s in range(1,83) if all((h-s)%83 >= k for h in range(1,k))]
        outcomes = {}
        for a,b in combinations(rows,2):
            cols = views(rows,a,b)
            family = {}
            for s in valid:
                g = segments(cols,83,k,s)
                desired = check.get((a,b))
                if desired and desired <= g["horizon"]:
                    g["opening"] = summarize(g,desired)
                family[s] = g
            outcomes[f"{a}-{b}"] = family
        report[k] = outcomes
        print("width",k,"earliest/common",
              [(f"{a}-{b}",min(x["horizon"] for x in outcomes[f"{a}-{b}"].values()),
                max(x["horizon"] for x in outcomes[f"{a}-{b}"].values()),
                min((x["opening"]["min_triggers"] for x in outcomes[f"{a}-{b}"].values() if "opening" in x),default=None))
               for a,b in check],flush=True)
    controls = []
    for i in range(2):
        fixture = json.loads((PRIOR/f"{i}.json").read_bytes())
        pair = []
        for (a,b),length in check.items():
            cols = views(fixture["ciphertext"],a,b)[:length]
            tested = segments(cols,83,37,37)
            schedule = [t+1 for t,h in enumerate(fixture["tapes"][a][:length]) if h == 0]
            start = 0
            for end in schedule:
                assert end in tested["triggers"][start]
                start = end
            assert tested["clock_end"][start] >= length
            pair.append(dict(pair=[a,b],truth=schedule,result=tested,summary=summarize(tested,length)))
        controls.append(pair)
    files = (CORPUS,Path(__file__),HERE/"PLAN.md",PRIOR/"0.json",PRIOR/"1.json")
    receipt = dict(target=report,controls=controls,
                   hashes={str(p.relative_to(ROOT)):digest(p) for p in files})
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()

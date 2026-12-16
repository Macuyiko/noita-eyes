"""Audit relative-position rules with an independent graph and short decks."""

import json
import random
from collections import Counter, defaultdict, deque
from itertools import permutations, product
from pathlib import Path

from relations import Positions
from run import CORPUS, EARLY, HERE, ROOT, SOURCES, TREE, cohort, digest, probe, tape_tree


def emitted(rows,route,n,s):
    by_panel = [{t for t,mask in route if mask >> p & 1} for p in range(len(rows))]
    for row,times in zip(rows,by_panel,strict=True):
        if not times:
            continue
        start = min(times)
        history = []
        for t in sorted(times):
            history.append(t-start)
            yield tuple(history),row[t],((start-1)*s)%n


def consistent(equations,n):
    arcs = defaultdict(list)
    for a,b,s in equations:
        arcs[b].append((a,s))
        arcs[a].append((b,-s))
    seen = {}
    for root in arcs:
        if root in seen:
            continue
        seen[root] = 0
        taken = {0}
        stack = deque([root])
        while stack:
            x = stack.popleft()
            for y,offset in arcs[x]:
                place = (seen[x]+offset)%n
                if y in seen:
                    if seen[y] != place:
                        return False
                else:
                    if place in taken:
                        return False
                    seen[y] = place
                    taken.add(place)
                    stack.append(y)
    return True


def graph(rows,route,n,s,key=None):
    stamps = defaultdict(set)
    histories = defaultdict(list)
    for sig,card,phase in emitted(rows,route,n,s):
        stamps[sig,card].add(phase)
        histories[sig].append((card,phase))
    equations = []
    for these in histories.values():
        x,a = these[0]
        for y,b in these[1:]:
            if x == y and a == b:
                continue
            if key is not None:
                assert (key.index(x)-key.index(y))%n == (a-b)%n
            equations.append((x,y,a-b))
    return sum(len(phases)>1 for phases in stamps.values()),consistent(equations,n)


def search_oracle(rows,n,k,s):
    decks = list(permutations(range(n)))
    width = range(k,n)
    result = [0,0,0]
    cache = {}
    coordinates = [(p,t) for p,row in enumerate(rows) for t in range(1,len(row))]
    for flags in range(1<<len(coordinates)):
        route = [(t,1<<p) for i,(p,t) in enumerate(coordinates) if flags >> i & 1]
        resets = set(route)
        demands = {():{}}
        entrant = {}
        rejected = False
        for p,row in enumerate(rows):
            history = ()
            origin = list(range(n))
            for t,card in enumerate(row[1:],1):
                on = (t,1<<p) in resets
                slots = set(origin[:1] if on else origin[1:k])
                new = demands[history]
                new[card] = new.get(card,slots) & slots
                if not new[card]:
                    rejected = True
                    break
                if on:
                    history = (*history,t)
                    if entrant.setdefault(history,card) != card:
                        rejected = True
                        break
                    demands.setdefault(history,{})
                    origin = list(range(n))
                else:
                    origin = origin[s:]+origin[:s]
            if rejected:
                break
        if rejected:
            continue
        supported = set(width)
        for history,frame in demands.items():
            target = entrant.get(history)
            code = target,tuple(sorted((c,tuple(sorted(h))) for c,h in frame.items()))
            if code not in cache:
                kept = [q for q in decks if all(q.index(c) in places for c,places in frame.items())]
                cache[code] = ({q.index(target) for q in kept} if target is not None
                               else set(width) if kept else set())
            supported &= cache[code]
            if not supported:
                break
        if supported:
            bits = sum(1<<d for d in supported)
            result[0] |= bits
            conflicts,relations = graph(rows,route,n,s)
            if not conflicts:
                result[1] |= bits
            if relations:
                result[2] |= bits
    return result


def miniature(old):
    checked = 0
    for i,f in enumerate(old["tiny"]):
        n,k,s = (f[z] for z in ("n","k","s"))
        rows = [r[:6] for r in f["rows"]]
        if i%4 == 1:
            rows[0][1:3] = [0,1]
            rows[1][1:3] = [1,0]
        expected = search_oracle(rows,n,k,s)
        got = cohort.probe(rows,n,k,s,list(range(k,n)))
        assert got["possible"] == expected[0] and not got["unknown"]
        for shortcut,relations,which in ((False,False,1),(True,False,1),(True,True,2)):
            out = probe(rows,n,k,s,((1<<n)-1)^((1<<k)-1),(),shortcut=shortcut,relations=relations)
            assert out["possible"] == expected[which] and not out["unknown"]
        checked += 1 << sum(len(r)-1 for r in rows)
    return checked


def weighted_check():
    rng = random.Random(117200)
    count = 0
    for n in (5,7,83):
        for _ in range(25):
            layout = Positions(n)
            stack = []
            for _ in range(100):
                if stack and rng.randrange(3) == 0:
                    _,token = stack.pop()
                    layout.undo(token)
                else:
                    edge = rng.randrange(n),rng.randrange(n),rng.randrange(n)
                    valid = consistent([x for x,_ in stack]+[edge],n)
                    token = layout.add(*edge)
                    assert (token is not False) == valid
                    if valid:
                        stack.append((edge,token))
                    count += 1
    return count


def physical_fixed():
    n,k = 5,2
    decks = list(permutations(range(n)))
    seen = 0
    for q,g,s in product(decks,[g for g in decks if g.index(0) >= k],(2,3)):
        tapes = ((0,1,1,0,1,0),(1,0,1,1,0,1),(1,1,0,1,1,0))
        rows = []
        for tape in tapes:
            deck = q
            row = [0]
            for head in tape:
                row.append(deck[head])
                deck = deck[s:]+deck[:s] if head else tuple(deck[i] for i in g)
            rows.append(row)
        assert graph(rows,tape_tree(tapes),n,s,q) == (0,True)
        seen += 1
    return seen


def validate_witnesses(rows,out,policies,strict):
    n,k,s = (out[x] for x in ("n","k","s"))
    certifier = cohort.Search(rows,n,k,s,1,1,ties=policies)
    aggregate = 0
    for d,mask,route in out["witnesses"]:
        violations,good = graph(rows,route,n,s)
        assert not violations and (good or not strict)
        assert (certifier.supported(route) & out["admitted"]) == mask and mask >> d & 1
        for pair,stop in policies:
            selected = {p:{t for t,m in route if t < stop and m >> p & 1} for p in cohort.indices(pair)}
            assert len({frozenset(s) for s in selected.values()}) == 1
        aggregate |= mask
    assert aggregate == out["possible"]
    assert (out["possible"]|out["failed"]|out["unknown"]) == out["admitted"]
    assert sum(out[x].bit_count() for x in ("possible","failed","unknown")) == out["admitted"].bit_count()


def main():
    data = json.loads(CORPUS.read_bytes())
    names = data["names"]
    rows = [data["full"][p] for p in names]
    old = json.loads(EARLY.read_bytes())
    assert sum(map(len,rows)) == 1036
    prior = {p:json.loads((TREE/f"{p}.json").read_bytes()) for p in ("result","tied")}
    conditions = prior["tied"]["conditions"]
    baseline = {}
    baseline_index = {}
    for scope,doc in prior.items():
        totals = Counter()
        by_width = {}
        for width,settings in doc["target"].items():
            by_width[width] = {}
            for s,record in settings.items():
                cases = [graph(rows,v[2],83,int(s)) for v in record["witnesses"]]
                totals.update(saved=len(cases),violations=sum(bool(a) for a,_ in cases),relational_failures=sum(not b for _,b in cases))
                by_width[width][s] = [a for a,_ in cases]
        baseline[scope] = dict(totals)
        baseline_index[scope] = by_width
    totals = {}
    inputs = {}
    for mode in ("result","shortcut","relations"):
        path = HERE/f"{mode}.json"
        receipt = json.loads(path.read_bytes())
        assert all(digest(ROOT/p) == h for p,h in receipt["hashes"].items())
        assert receipt["baseline_conflicts"] == baseline_index
        summary = {}
        for scope,doc in receipt["target"].items():
            expected_scope = prior[scope]["target"]
            summary[scope] = {}
            for width,settings in doc.items():
                count = Counter()
                assert set(settings) == {s for s,r in expected_scope[width].items() if r["possible"]}
                for s,out in settings.items():
                    assert out["admitted"] == expected_scope[width][s]["possible"]
                    validate_witnesses(rows,out,conditions if scope == "tied" else (),mode == "relations")
                    count.update({x:out[x].bit_count() for x in ("possible","failed","unknown")})
                    count.update(saved=len(out["witnesses"]),shortcut_attempts=out["detach_attempts"],
                                 relative_prunes=out["relation_prunes"])
                summary[scope][width] = dict(count)
        full = [(f["rows"],f["tapes"],f["root"],f["s"],()) for f in old["plants"]]
        for path2 in SOURCES:
            f = json.loads(path2.read_bytes())
            full.append(([[0]+f["ciphertext"][p] for p in names],[f["tapes"][p] for p in names],f["key"],37,conditions))
        for out,(r,t,key,s,ties) in zip(receipt["plants"],full,strict=True):
            assert graph(r,tape_tree(t),83,s,key) == (0,True)
            validate_witnesses(r,out,ties,mode == "relations")
        totals[mode] = dict(summary=summary,control_passes=sum(bool(p["possible"]) for p in receipt["plants"]))
        inputs[mode] = digest(path)
    audit = dict(status="PASS",inputs=inputs,code_sha256=digest(Path(__file__)),old_trees=baseline,
                 totals=totals,tiny_flag_schedules=miniature(old),weighted_operations=weighted_check(),
                 fixed_physical_keys=physical_fixed())
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(audit,flush=True)


if __name__ == "__main__":
    main()

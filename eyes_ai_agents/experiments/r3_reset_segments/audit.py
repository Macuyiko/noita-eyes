"""Independently rebuild the complete segment graph and check small schedules."""

import hashlib
import json
import random
from collections import deque
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inject(domains):
    # Find augmenting paths with explicit BFS rather than recursive bitsets.
    owners,selected = {},{}
    for c in domains:
        queue = deque([c])
        frontier = {c}
        path = {}
        empty = None
        while queue and empty is None:
            eye = queue.popleft()
            for r in sorted(domains[eye]):
                if r in path:
                    continue
                path[r] = eye
                if r not in owners:
                    empty = r
                    break
                other = owners[r]
                if other not in frontier:
                    frontier.add(other)
                    queue.append(other)
        if empty is None:
            return False
        r = empty
        while r is not None:
            eye = path[r]
            next_r = selected.get(eye)
            owners[r] = eye
            selected[eye] = r
            r = next_r
    return True


def rebuild(cols,n,width,stride):
    stops = [-1]*(len(cols)+1)
    triggers = [[] for _ in stops]
    reach = {0}
    for start in range(len(stops)):
        if start not in reach:
            continue
        order = list(range(n))
        stops[start] = start
        pinned = {next(iter(cols[start-1])):set(order[width:])} if start else {}
        for i in range(start,len(cols)):
            labels = cols[i]
            if len(labels) == 1:
                c = next(iter(labels))
                if order[0] in pinned.get(c,set(order)) and inject(pinned | {c:{order[0]}}):
                    triggers[start].append(i+1)
                    reach.add(i+1)
            allowed = set(order[1:width])
            for c in labels:
                pinned[c] = pinned.get(c,set(order)) & allowed
            if not inject(pinned):
                break
            order = order[stride:]+order[:stride]
            stops[start] = i+1
    return dict(horizon=max(stops),clock_end=stops,triggers=triggers)


def check_summary(graph,length,result):
    # Count and minimize by recursion on the first trigger within the remaining tape.
    from functools import cache
    clocks,steps = graph["clock_end"],graph["triggers"]

    @cache
    def tails(i):
        count = int(clocks[i] >= length)
        best = 0 if count else length+1
        marks = set()
        for end in steps[i]:
            if end > length:
                continue
            n,low,rest = tails(end)
            if n:
                count += n
                best = min(best,1+low)
                marks.update(rest | {end})
        return count,best,marks

    total,minimum,possible = tails(0)
    assert total == result["schedules"] and minimum == result["min_triggers"]
    assert sorted(possible) == result["possible"]
    previous = 0
    for t in result["min_example"]:
        assert t in steps[previous]
        previous = t
    assert clocks[previous] >= length and len(result["min_example"]) == minimum


def brute(cols,shape,n,k,s):
    # From each start, literally try every deck until one realizes this run.
    start = 0
    for end in [i+1 for i,v in enumerate(shape) if v]+[len(cols)]:
        if end == start:
            continue
        okay = False
        for q in permutations(range(n)):
            if start and next(iter(cols[start-1])) in q[:k]:
                continue
            deck = list(q)
            failed = False
            for i in range(start,end):
                valid = {deck[0]} if shape[i] else set(deck[1:k])
                if not cols[i] <= valid:
                    failed = True
                    break
                deck = deck[s:]+deck[:s]
            if not failed:
                okay = True
                break
        if not okay:
            return False
        start = end
    return True


def tiny():
    from run import segments,summarize
    total = 0
    for seed in range(18):
        rng = random.Random(116000+seed)
        cols = [set(rng.sample(range(5),rng.randrange(1,3))) for i in range(6)]
        graph = segments([sorted(c) for c in cols],5,2,2)
        for n in range(1,len(cols)+1):
            ways = [shape for shape in product((0,1),repeat=n) if brute(cols[:n],shape,5,2,2)]
            if ways:
                assert n <= graph["horizon"]
                info = summarize(graph,n)
                assert info["schedules"] == len(ways) and info["min_triggers"] == min(map(sum,ways))
                assert info["possible"] == [i+1 for i in range(n) if any(m[i] for m in ways)]
            else:
                assert n > graph["horizon"]
            total += 2**n
    return total


def main():
    raw = (HERE/"result.json").read_bytes()
    data = json.loads(raw)
    for path,value in data["hashes"].items():
        assert digest((ROOT/path).read_bytes()) == value
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = {p:corpus["full"][p][1:] for p in corpus["names"]}
    assert sum(map(len,rows.values())) == 1027
    pairs = list(combinations(rows,2))
    seen = 0
    for mode,profile in data["target"].items():
        k = int(mode)
        assert set(profile) == {f"{a}-{b}" for a,b in pairs}
        strides = [s for s in range(1,P) if not set(range(1,k)) & {(s+i)%P for i in range(k)}]
        for a,b in pairs:
            cols = [set(v) for v in zip(rows[a],rows[b])]
            checks = profile[f"{a}-{b}"]
            assert list(map(int,checks)) == strides
            for s,r in checks.items():
                result = rebuild(cols,P,k,int(s))
                assert result == {p:v for p,v in r.items() if p != "opening"}
                opening = {("E1","W1"):49,("E4","E5"):43}.get((a,b))
                if opening and result["horizon"] >= opening:
                    check_summary(result,opening,r["opening"])
                else:
                    assert "opening" not in r
                seen += 1
    for i,control in enumerate(data["controls"]):
        plant = json.loads((HERE.parent/f"r3_shape_recovery/{i}.json").read_bytes())
        for case in control:
            a,b = case["pair"]
            n = 49 if a == "E1" else 43
            cols = [set(v) for v in zip(plant["ciphertext"][a][:n],plant["ciphertext"][b][:n],strict=True)]
            result = rebuild(cols,P,37,37)
            assert result == case["result"]
            check_summary(result,n,case["summary"])
            starts = [0,*case["truth"]]
            assert all(y in result["triggers"][x] for x,y in zip(starts,starts[1:]))
            assert result["clock_end"][starts[-1]] >= n
    small = tiny()
    payload = dict(status="PASS",result_sha256=digest(raw),code_sha256=digest(Path(__file__).read_bytes()),
                   graph_checks=seen,tiny_shape_enumerations=small,control_openings=4)
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()

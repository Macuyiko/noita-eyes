import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N921 = HERE.parent / "naugam_layer_matching/result.json"
PARAM = (83, 33, 8, 41)
INF = 10000


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def transitions(param, cap):
    n,d,s,_ = param
    result = []
    for p in range(n):
        passive_head = (p-d) % n
        choices = []
        if passive_head < cap:
            choices.append(((p - d + s) % n, 1))
        if cap > (p < cap) + (passive_head < cap):
            choices.append(((p+s) % n, 0))
        result.append(choices)
    return result


def project(masks, left, right, param):
    n,d,s,k = param
    start_cap = n if left == 0 else k
    possible = [[INF]*n for _ in range(left+1,right+1)]
    for h in range(start_cap):
        q = (h+d+s) % n
        if masks[left] >> h & 1 and masks[left+1] >> q & 1:
            possible[0][q] = 0
    silent = transitions(param,k)
    for step in range(left+1,right):
        previous, following = possible[step-left-1:step-left+1]
        for q,cost in enumerate(previous):
            if cost == INF:
                continue
            for dest,passive in silent[q]:
                if masks[step+1] >> dest & 1:
                    following[dest] = min(following[dest],cost+passive)
    minimum = min(possible[-1][:k])
    future = {q for q in range(k) if masks[right] >> q & 1}
    valid = []
    for step in range(right-1,left,-1):
        reached = set()
        may_passive = False
        for q, choices in enumerate(silent):
            if not masks[step] >> q & 1:
                continue
            for dest,passive in choices:
                if dest in future:
                    reached.add(q)
                    may_passive |= bool(passive) and possible[step-left-1][q] < INF
        if may_passive:
            valid.append(step)
        future = reached
    return minimum, sorted(valid)


def brute(masks,left,right,param):
    n,d,s,k = param
    start_cap = n if left == 0 else k
    best = INF
    union = set()
    for heads in itertools.product(range(start_cap),*(range(k) for _ in range(right-left-1))):
        q = heads[0]
        events = set()
        for i,h in enumerate(heads,left):
            if not masks[i] >> q & 1 or (h==q) != (i==left):
                break
            partner = (h+d) % n
            deck = list(range(n))
            deck[h],deck[partner] = deck[partner],deck[h]
            deck = deck[-s:]+deck[:-s] if s else deck
            if q == partner:
                events.add(i)
            q = deck.index(q)
        else:
            if q < k and masks[right] >> q & 1:
                best = min(best,len(events))
                union.update(events)
    return best,sorted(union)


def schedule(jobs):
    demand = [job["eligible"] for job in jobs for _ in range(job["minimum"])]
    owner = {}

    def augment(task, seen):
        for step in demand[task]:
            if step in seen:
                continue
            seen.add(step)
            if step not in owner or augment(owner[step],seen):
                owner[step] = task
                return True
        return False

    for task in range(len(demand)):
        seen = set()
        if not augment(task,seen):
            return dict(status="DEFICIT_UNCERTIFIED",
                        certificate=dict(tasks=sorted([task]+[owner[s] for s in seen]),steps=sorted(seen)))
    free = set(x for options in demand for x in options) - owner.keys()
    avoidable = free.copy()
    while True:
        found = {step for step,task in owner.items() if set(demand[task]) & avoidable}
        if found <= avoidable:
            break
        avoidable |= found
    locked = sorted(owner.keys() - avoidable)
    return dict(status="FEASIBLE_RELAXATION",assignment=sorted([task,step] for step,task in owner.items()),
                forced_steps=locked)


def preflight():
    rng = random.Random(926000)
    for _ in range(400):
        n = rng.choice([5,7])
        param = (n,rng.randrange(1,n),rng.randrange(n),rng.randrange(1,n))
        left = rng.randrange(2)
        right = left + rng.randrange(1,5)
        masks = [rng.randrange(1,1<<n) for _ in range(right+1)]
        assert project(masks,left,right,param) == brute(masks,left,right,param)
    return 400


def panel(row, domains, truth, param):
    jobs = []
    records = []
    prev = {}
    for right,code in enumerate(row):
        if code in prev:
            left = prev[code]
            masks = [layer[code] for layer in domains[:right+1]]
            minimum, eligible = project(masks,left,right,param)
            record = dict(card=code,gap=[left,right],minimum=minimum,eligible=eligible)
            if truth is not None:
                actual = [t for t in range(left+1,right) if truth[t] == code]
                assert minimum <= len(actual) and set(actual) <= set(eligible)
                record["planted_passive"] = actual
            records.append(record)
            if 0 < minimum < INF:
                jobs.append(record)
        prev[code] = right
    if any(r["minimum"] == INF for r in records):
        return dict(gaps=records,status="EMPTY_TRACE_UNCERTIFIED")
    result = schedule(jobs)
    if truth is not None:
        assert result["status"] == "FEASIBLE_RELAXATION"
    return dict(gaps=records,positive_gaps=len(jobs),demand=sum(r["minimum"] for r in jobs),**result)


def actual_passive(source,p):
    n,d,s,_ = PARAM
    deck = source["key"][:]
    passive = []
    for c,h in zip(source["rows"][p],source["words"][p],strict=True):
        assert deck[h] == c
        j = (h+d) % n
        passive.append(deck[j])
        deck[h],deck[j] = deck[j],deck[h]
        deck = deck[-s:]+deck[:-s]
    return passive


def main():
    output = HERE/"result.json"
    assert not output.exists()
    old = read(N921)
    tiny = preflight()
    paths = [ROOT/f"experiments/naugam_frequency_tempering/source{i}.json" for i in range(2)]
    sources = [read(p) for p in paths]
    corpus = ROOT/"data/corpus.json"
    raw = read(corpus)
    datasets = [s["rows"] for s in sources]+[[raw["full"][n] for n in raw["names"]]]
    results = []
    for i,(rows,saved) in enumerate(zip(datasets,old["outcomes"],strict=True)):
        assert sum(map(len,rows)) == 1036 and saved["status"] == "FIXED_POINT"
        begin = time.monotonic()
        records = []
        for p,(row,dom) in enumerate(zip(rows,saved["domains"],strict=True)):
            if time.monotonic()-begin >= 120:
                break
            records.append(panel(row,dom,actual_passive(sources[i],p) if i<2 else None,PARAM))
        results.append(dict(panels=records,seconds=time.monotonic()-begin))
        print(i,[(len(r["gaps"]),r.get("positive_gaps"),r.get("demand"),len(r.get("forced_steps",[])),r["status"]) for r in records], flush=True)
    inputs = paths+[corpus,N921,HERE/"run.py",HERE/"PLAN.md"]
    output.write_text(json.dumps(dict(tiny_cases=tiny,cases=results,
        key_hashes=[hashlib.sha256(bytes(s["key"])).hexdigest() for s in sources],
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in inputs}),indent=2))


if __name__ == "__main__":
    main()

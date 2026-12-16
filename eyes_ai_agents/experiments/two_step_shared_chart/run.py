import hashlib
import itertools
import json
import random
import runpy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/two_step_repeat_chains/windows.json"
WHEEL = runpy.run_path(str(ROOT / "experiments/adaptive_wheel_windows/run.py"))
Q = 83
ALL = (1 << Q) - 1


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def up(mask, k):
    return ((mask << k) | (mask >> (Q - k))) & ALL


def perfect(domains):
    owner = [-1] * Q

    def insert(label, tried):
        for site in indices(domains[label]):
            if tried[site]:
                continue
            tried[site] = True
            if owner[site] < 0 or insert(owner[site], tried):
                owner[site] = label
                return True
        return False

    order = sorted(range(Q), key=lambda label: domains[label].bit_count())
    if not all(insert(label, [False] * Q) for label in order):
        return None
    return owner


def retain_bijective(domains):
    owner = perfect(domains)
    if owner is None:
        return None
    connect = []
    for options in domains:
        connect.append(sum(1 << owner[c] for c in indices(options)))
    # Label l -> owner[c] is an alternating edge in the chosen matching.
    # An unused edge can be in another bijection precisely if it lies
    # on an alternating cycle.
    graph = connect[:]
    for b in range(Q):
        if graph[b] == ALL:
            bit = 1 << b
            for a in range(Q):
                if graph[a] & bit:
                    graph[a] = ALL
        else:
            bit, targets = 1 << b, graph[b]
            for a in range(Q):
                if graph[a] & bit:
                    graph[a] |= targets
    return [sum(1 << c for c in indices(options) if graph[owner[c]] & (1 << label))
            for label, options in enumerate(domains)]


def filter_chart(trie, pair, width, limit=20, initial=None):
    labels, links, _ = trie
    a, b = pair
    domains = ([ALL] * Q) if initial is None else list(initial)
    children = [tuple(row.values()) for row in links]
    spread = WHEEL["dilation"]
    trace = []
    for _ in range(limit):
        readable = [spread(domain, 0, width - 1) for domain in domains]
        back = [0] * len(labels)
        next_post = [ALL] * len(labels)
        for node in range(len(labels) - 1, 0, -1):
            joined = ALL
            for child in children[node]:
                joined &= back[child]
            next_post[node] = joined
            back[node] = readable[labels[node]] & (up(joined, Q - a) | up(joined, Q - b))
        if any(not (back[node] & 1) for node in children[0]):
            return "path", domains, trace
        forward = [0] * len(labels)
        for node in children[0]:
            forward[node] = 1
        refined = domains[:]
        seen = {}
        for node in range(1, len(labels)):
            x = forward[node]
            assert x
            label = labels[node]
            sites = seen.get(x)
            if sites is None:
                sites = spread(x, Q - width + 1, Q) if width > 1 else x
                seen[x] = sites
            refined[label] &= sites
            if not refined[label]:
                return "symbol", domains, trace
            after = next_post[node] & (up(x, a) | up(x, b))
            for child in children[node]:
                forward[child] = after
        refined = retain_bijective(refined)
        if refined is None:
            return "matching", domains, trace
        trace.append(sum(mask.bit_count() for mask in refined))
        if refined == domains:
            return "stable", domains, trace
        domains = refined
    return "capped", domains, trace


def run_candidate(job):
    frame, tree, pair, width = job
    result, domains, trace = filter_chart(tree, pair, width)
    return [frame, pair, width, result, trace, domains if result in ("stable", "capped") else None]


def plant(tree, pair, width, seed):
    _, edges, routes = tree
    rng = random.Random(seed)
    chart = rng.sample(range(Q), Q)
    heads = [None] * len(edges)
    heads[0] = 0
    values = [-1] * len(edges)
    for node, nexts in enumerate(edges):
        x = heads[node]
        for child, p in zip(nexts.values(), rng.sample(range(width), len(nexts))):
            values[child] = chart[(x + p) % Q]
            heads[child] = (x + rng.choice(pair)) % Q
    return [[values[c] for c in route] for route in routes], [chart.index(i) for i in range(Q)]


def calibrate_matching():
    rng = random.Random(1081)
    for _ in range(64):
        domains = [rng.randrange(1, 32) for _ in range(5)] + [1 << j for j in range(5, Q)]
        valid = [p for p in itertools.permutations(range(5))
                 if all(domains[i] & 1 << c for i, c in enumerate(p))]
        actual = retain_bijective(domains)
        if not valid:
            assert actual is None
        else:
            expected = [sum(1 << x for x in set(p[i] for p in valid)) for i in range(5)]
            assert actual[:5] == expected and actual[5:] == domains[5:]


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    raw = json.loads(data)
    full = [raw["full"][name] for name in raw["names"]]
    assert sum(map(len, full)) == 1036
    prior_data = PRIOR.read_bytes()
    prior = json.loads(prior_data)
    assert prior["corpus_sha256"] == hashlib.sha256(data).hexdigest()
    calibrate_matching()
    cases = {}
    controls = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for frame, skip in (("ordinary", 0), ("external", 1)):
            tree = WHEEL["build_trie"]([row[skip:] for row in full])
            for seed, pair, width in [(108100, (41, 42), 41), (108101, (30, 53), 23)]:
                panels, q = plant(tree, pair, width, seed + skip * 10)
                source = WHEEL["build_trie"](panels)
                assert source[2] == tree[2]
                status, domains, trace = filter_chart(source, pair, width)
                assert status in ("stable", "capped") and all(domain & 1 << v for domain, v in zip(domains, q))
                controls.append([frame, seed, pair, width, panels, q, trace])
            candidates = [(frame, tree, row["pair"], row["maximum"])
                          for row in prior["frames"][frame]["outcomes"] if row["minimum"] <= row["maximum"]]
            outcomes = list(pool.map(run_candidate, candidates, chunksize=6))
            summary = {label: sum(r[3] == label for r in outcomes)
                       for label in ("path", "symbol", "matching", "stable", "capped")}
            cases[frame] = {"outcomes": outcomes, "summary": summary}
            print(frame, summary, flush=True)
    receipt = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
               "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "prior_sha256": hashlib.sha256(prior_data).hexdigest(),
               "controls": controls, "cases": cases, "prior_exposure": True,
               "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

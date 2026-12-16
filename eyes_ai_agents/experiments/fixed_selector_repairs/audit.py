import gzip
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def assignment(cost):
    """Successive shortest augmenting paths on a square assignment."""
    n = len(cost)
    u, v = [0]*(n+1), [0]*(n+1)
    column_owner = [0]*(n+1)
    parent = [0]*(n+1)
    for i in range(1, n+1):
        column_owner[0] = i
        minima = [10**9]*(n+1)
        visited = [False]*(n+1)
        j = 0
        while True:
            visited[j] = True
            row = column_owner[j]
            delta, nxt = 10**9, 0
            for k in range(1, n+1):
                if visited[k]:
                    continue
                val = cost[row-1][k-1] - u[row] - v[k]
                if val < minima[k]:
                    minima[k], parent[k] = val, j
                if minima[k] < delta:
                    delta, nxt = minima[k], k
            for k in range(n+1):
                if visited[k]:
                    u[column_owner[k]] += delta
                    v[k] -= delta
                else:
                    minima[k] -= delta
            j = nxt
            if column_owner[j] == 0:
                break
        while j:
            k = parent[j]
            column_owner[j] = column_owner[k]
            j = k
    return [i-1 for i in column_owner[1:]], u[1:], v[1:]


def certificate(weights, group_count, minimum):
    extra = N - group_count*minimum
    matrix = [[weights[min(a,b), max(a,b)] if a != b else 0 for b in range(N)] for a in range(N)]
    high = max(max(row) for row in matrix)
    m, u, v = assignment([[high - w for w in row] for row in matrix])
    left, right = [high-x for x in u], [-x for x in v]
    assert sorted(m) == list(range(N))
    assert all(left[a]+right[b] >= matrix[a][b] for a in range(N) for b in range(N))
    rotation = sum(left)+sum(right)
    assert rotation == sum(matrix[a][b] for b, a in enumerate(m))
    # A pair counts twice in its directed 2-cycle. A triangle counts once in a 3-cycle.
    base = rotation//2 if minimum == 2 else rotation
    scores = []
    for row in matrix:
        best = sorted(row, reverse=True)
        scores.append(2*sum(best[:minimum]) + sum(best[minimum:minimum+extra-1]))
    extra_bound = sum(sorted(scores, reverse=True)[:extra])//2
    return dict(max_assignment=rotation, base_bound=base, extra_bound=extra_bound,
                upper=base+extra_bound, order=m, left_dual=left, right_dual=right)


def replay_flow(proof, weighted):
    edges = sorted((a, b) for a, b in weighted if a != b)
    assert [tuple(r[:2]) for r in proof["flows"]] == edges
    scale = proof["scale"]
    assert scale == 1000 and len(proof["prices"]) == N
    assert all(p >= 0 for p in proof["prices"]) and proof["rho"] >= 0
    total = sum(weighted[a,b] for a,b in edges)*scale
    common = {(a, -2): p+proof["rho"] for a, p in enumerate(proof["prices"])}
    infinity = total+sum(common.values())+1
    for i, (a, b) in enumerate(edges, start=N):
        common[-1,i] = scale*weighted[a,b]
        common[i,a] = common[i,b] = infinity
    for a, b, value, flow in proof["flows"]:
        assert value >= total + 2*proof["rho"]
        capacities = {**common, (-1,a): infinity, (-1,b): infinity}
        tally = Counter()
        used = set()
        for u, v, w in flow:
            assert (u,v) not in used and 0 < w <= capacities[u,v]
            used.add((u,v))
            tally[u] += w
            tally[v] -= w
        assert +tally == Counter({-1: value}) and -tally == Counter({-2: value})
    upper = (sum(proof["prices"])+9*proof["rho"])//scale
    assert proof["upper"] == upper
    return upper


def whole_passages(rows, spans):
    result = {}
    for trim in (0, 1):
        tables = [
            list(zip(rows[p][a+trim:a+n], rows[q][b+trim:b+n], strict=True))
            for p, a, q, b, n in spans
        ]
        for selector_count, min_size in ((37, 2), (26, 3)):
            admitted = []
            for mask in range(1 << len(tables)):
                graph = [set() for _ in range(N)]
                for x, pairs in enumerate(tables):
                    if (mask >> x) & 1:
                        for a, b in pairs:
                            graph[a].add(b)
                            graph[b].add(a)
                pending = set(range(N))
                sizes = Counter()
                while pending:
                    work = [pending.pop()]
                    for a in work:
                        fresh = graph[a] & pending
                        pending -= fresh
                        work.extend(fresh)
                    sizes[len(work)] += 1
                complete = sum(n for s, n in sizes.items() if s >= min_size)
                ones, twos = sizes[1], sizes[2]
                if min_size == 2:
                    complete += ones//2
                else:
                    complete += min((ones+2*twos)//3, (ones+twos)//2)
                if complete >= selector_count:
                    admitted.append([i for i in range(len(tables)) if (mask >> i) & 1])
            best = max(map(len, admitted))
            result[f"{selector_count}_{trim}"] = dict(count=len(admitted), maximum=best,
                                                       subsets=[s for s in admitted if len(s) == best])
    return result


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    report_bytes = (HERE / "result.json").read_bytes()
    report = json.loads(report_bytes)
    assert report["corpus_sha256"] == sha(raw)
    assert report["source_sha256"] == sha((HERE / "run.py").read_bytes())
    rows = json.loads(raw)["full"]
    tightened_bytes = (HERE / "tightened.json.gz").read_bytes()
    tighter = json.loads(gzip.decompress(tightened_bytes))
    assert tighter["prior_sha256"] == sha(report_bytes)
    assert tighter["source_sha256"] == sha((HERE / "tighten.py").read_bytes())
    assert sum(map(len, rows.values())) == 1036
    summaries = {}
    for case in report["cases"]:
        written = Counter({(a,b): w for a,b,w in case["weighted"]})
        if "trim" in case:
            expected = Counter()
            for p, a, q, b, n in report["spans"]:
                for offset in range(case["trim"], n):
                    x, y = rows[p][a+offset], rows[q][b+offset]
                    expected[(min(x,y), max(x,y))] += 1
            assert expected == written
        tag = case["tag"]
        log = (HERE / f"{tag}.log").read_bytes()
        assert case["log_sha256"] == sha(log)
        assert case["search_started"] == (b"Starting search at" in log)
        if "groups" in case:
            table = {a: i for i, group in enumerate(case["groups"]) for a in group}
            assert sorted(a for group in case["groups"] for a in group) == list(range(N))
            assert len(case["groups"]) == case["count"]
            assert all(len(group) >= case["minimum"] for group in case["groups"])
            kept = sum(w for (a,b), w in written.items() if a != b and table[a] == table[b])
            assert kept == case["kept_nonloops"] <= case["bound"]
        else:
            kept = None
        budget = certificate(written, case["count"], case["minimum"])
        nonloops = sum(w for (a,b),w in written.items() if a != b)
        raw_count = sum(written.values())
        get = dict(raw_pairs=raw_count, nonloops=nonloops, independent_minimum_repairs=max(0, nonloops-budget["upper"]),
                   witness_repairs=None if kept is None else nonloops-kept,
                   native_minimum_repairs=max(0, nonloops-case["bound"]),
                   certificate=budget)
        if tag in tighter["cases"]:
            improvement = tighter["cases"][tag]
            plant = improvement["witness"]
            assert len(plant["groups"]) == case["count"]
            assert all(len(group) >= case["minimum"] for group in plant["groups"])
            assert sorted(a for group in plant["groups"] for a in group) == list(range(N))
            positions = {v: p for p, group in enumerate(plant["groups"]) for v in group}
            claimed = sum(w for (a,b), w in written.items() if a != b and positions[a] == positions[b])
            assert claimed == plant["kept"]
            get["improved_witness_repairs"] = nonloops - claimed
            if case["count"] == 37:
                upper = replay_flow(improvement["proof"], written)
                assert upper >= claimed
                get["flow_minimum_repairs"] = nonloops-upper
                get["flow_proofs"] = len(improvement["proof"]["flows"])
        summaries[tag] = get
        print(tag, {k:v for k,v in get.items() if k != "certificate"}, flush=True)
    result = dict(status="PASS", result_sha256=sha(report_bytes), source_sha256=sha(Path(__file__).read_bytes()),
                  tightened_sha256=sha(tightened_bytes), summaries=summaries,
                  whole_passages=whole_passages(rows, report["spans"]))
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

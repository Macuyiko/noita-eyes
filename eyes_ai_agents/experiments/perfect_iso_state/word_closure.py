import itertools
import json
import sys
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, WINDOWS, digest
from selected import COPIES, REPEATS, policies


def build(trim, mask, gaps, cab):
    links = []
    for j, (a, i, b, k, length) in enumerate(WINDOWS):
        if mask >> j & 1:
            links.extend((("main", j), ((a, i+t), (b, k+t))) for t in range(trim, length))
    for t in cab:
        links.append((("caboose", t), tuple(
            (p, s+t+2*(j >= 2 and t >= gaps[j-2])) for j, (p, s) in enumerate(COPIES))))
    return links


def graph(rows, links):
    edges = defaultdict(list)
    for name, group in links:
        a, *rest = group
        for b in rest:
            edges[a].append((b, name))
            edges[b].append((a, name))
    tags = {}
    for p, row in rows.items():
        for i in range(len(row)):
            x = p, i
            if x in tags:
                continue
            tags[x] = x
            queue = [x]
            while queue:
                a = queue.pop()
                for b, _ in edges[a]:
                    if b not in tags:
                        tags[b] = x
                        queue.append(b)
    return tags, edges


def scan(rows, links):
    tag, edges = graph(rows, links)
    buckets = defaultdict(list)
    for pos, value in tag.items():
        buckets[value].append(pos)
    starts = []
    for group in buckets.values():
        for (a, i), (b, j) in itertools.combinations(sorted(group), 2):
            if i and j and tag[a, i-1] == tag[b, j-1]:
                continue
            starts.append((a, i, b, j))
    maxima = []
    failures = []
    for a, i, b, j in sorted(starts):
        length = 0
        while i+length < len(rows[a]) and j+length < len(rows[b]) and tag[a, i+length] == tag[b, j+length]:
            length += 1
        if length < 2:
            continue
        maxima.append(length)
        prev_a, prev_b = {}, {}
        first_a, first_b = {}, {}
        bad = None
        for k, (x, y) in enumerate(zip(rows[a][i:i+length], rows[b][j:j+length], strict=True)):
            left, right = prev_a.get(x), prev_b.get(y)
            by_distance = left != right
            by_map = first_a.get(x, y) != y or first_b.get(y, x) != x
            assert by_distance == by_map
            if by_map:
                witness = left if left is not None and rows[b][j+left] != y else right
                assert witness is not None
                bad = dict(left=[a, i, i+length], right=[b, j, j+length],
                           repeat_offsets=[witness, k], eye_pairs=[
                               [rows[a][i+t], rows[b][j+t]] for t in (witness, k)])
                break
            prev_a[x] = prev_b[y] = k
            first_a[x], first_b[y] = y, x
        if bad:
            failures.append(bad)
    return dict(runs=len(maxima), longest=max(maxima, default=0), failures=failures), edges


def evidence(r, edges):
    a, i, end = r["left"]
    b, j, _ = r["right"]
    traces = []
    for t in range(end-i):
        source, target = (a, i+t), (b, j+t)
        todo = deque([source])
        previous = {source: None}
        while todo and target not in previous:
            x = todo.popleft()
            for y, label in edges[x]:
                if y not in previous:
                    previous[y] = x, label
                    todo.append(y)
        assert target in previous
        trail = []
        while previous[target] is not None:
            p, label = previous[target]
            assert (target, label) in edges[p]
            trail.append((p, target, label))
            target = p
        traces.append(trail[::-1])
    return traces


def control():
    rows = {"a":[0,1,0,2], "b":[2,3,2,4], "c":[5,6,5,7]}
    ties = [(("toy", k), tuple((p,k) for p in rows)) for k in range(4)]
    assert not scan(rows, ties)[0]["failures"]
    # Two overlapping individually injective maps join to a bad word.
    rows = {"a":[0,1,2,0], "b":[3,4,5,6]}
    segments = [[(("toy", j), (("a",i), ("b",i))) for i in subset]
                for j, subset in enumerate((range(3), range(1,4)))]
    assert all(not scan(rows, s)[0]["failures"] for s in segments)
    assert scan(rows, segments[0]+segments[1])[0]["failures"]
    return True


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = []
    summary = []
    cache = {}
    for trim in range(2):
        for gap in itertools.product((11,12), repeat=2):
            for cab in ((), REPEATS, tuple(range(24))):
                outcomes = []
                for mask in range(16):
                    ties = build(trim, mask, gap, cab)
                    token = tuple(ties)
                    if token not in cache:
                        cache[token] = scan(rows, ties)
                    r, edges = cache[token]
                    outcomes.append(dict(mask=mask, runs=r["runs"], longest=r["longest"],
                                         failures=len(r["failures"])))
                    if mask == 15:
                        main = dict(trim=trim, gaps=gap, caboose=len(cab), **r)
                        if r["failures"]:
                            main["first_evidence"] = evidence(r["failures"][0], edges)
                            reduced = list(cab)
                            for t in cab:
                                candidate = [x for x in reduced if x != t]
                                if scan(rows, build(trim, mask, gap, candidate))[0]["failures"]:
                                    reduced = candidate
                            reduced_result, e = scan(rows, build(trim, mask, gap, reduced))
                            assert all(not scan(rows, build(trim, mask, gap,
                                    [x for x in reduced if x != t]))[0]["failures"] for t in reduced)
                            main["minimal_offsets"] = reduced
                            main["minimal_failure"] = reduced_result["failures"][0]
                            main["minimal_evidence"] = evidence(main["minimal_failure"], e)
                        summary.append(main)
                        print(trim, gap, len(cab), r["runs"], r["longest"], len(r["failures"]),
                              main.get("minimal_offsets"), flush=True)
                cases.append(dict(trim=trim, gaps=gap, caboose=len(cab), outcomes=outcomes))
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "WORD_CLOSURE_PLAN.md")},
                  coordinates="zero-based header-inclusive, half-open",
                  cases=cases, main=summary, control=control(), unique=len(cache))
    (HERE / "word_closure.json").write_text(json.dumps(receipt, separators=(",", ":"))+"\n",
                                             encoding="utf-8")


if __name__ == "__main__":
    main()

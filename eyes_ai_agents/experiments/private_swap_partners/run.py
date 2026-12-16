from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def constraints(rows, groups):
    graph = defaultdict(list)
    first = {}
    for n, row in rows.items():
        seen = {}
        first[n] = set()
        for raw, card in enumerate(row[1:], 1):
            here = (n, raw)
            if card in seen:
                before = (n, seen[card])
                graph[before].append((here, "card"))
                graph[here].append((before, "card"))
            else:
                first[n].add(raw)
            seen[card] = raw
    for group in groups:
        cells = [(n, t + 1) for n, t in group]
        for here in cells[1:]:
            graph[cells[0]].append((here, "group"))
            graph[here].append((cells[0], "group"))

    for i, group in enumerate(groups):
        by_panel = defaultdict(list)
        for n, t in group:
            if t + 1 in first[n]:
                by_panel[n].append(t + 1)
        for n, times in by_panel.items():
            if len(times) < 2:
                continue
            times.sort()
            if len(times) > 2:
                yield dict(group=i, panel=n, first=times, path=[])
                continue
            start = (n, times[0])
            queue = deque([start])
            back = {start: None}
            while queue:
                cell = queue.popleft()
                if cell[0] == n and cell[1] < times[0]:
                    path = []
                    while back[cell] is not None:
                        before, kind = back[cell]
                        path.append([before, cell, kind])
                        cell = before
                    yield dict(group=i, panel=n, first=times, path=path[::-1])
                    break
                for other, kind in graph[cell]:
                    if other not in back:
                        back[other] = (cell, kind)
                        queue.append(other)


def fixture():
    deck = list(range(6))
    heads = [0, 1, 0, 2, 3, 2, 1, 0, 3, 0, 2, 1]
    partner = [4, 4, 5, 5]
    row = [99]
    for head in heads:
        row.append(deck[head])
        p = partner[head]
        deck[head], deck[p] = deck[p], deck[head]
    groups = [[["toy", t] for t, h in enumerate(heads) if h == head] for head in range(4)]
    assert not list(constraints({"toy": row}, groups))
    assert list(constraints({"toy": [99, 0, 1, 2, 0]}, [[["toy", 0], ["toy", 1], ["toy", 2]]]))


def main():
    fixture()
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json"]
    corpus, policy = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = {p["name"]: list(constraints(rows, p["groups"])) for p in policy["policies"]}
    for name, certs in cases.items():
        print(name, len(certs), min(certs, key=lambda c: len(c["path"])) if certs else None)
    files += ["experiments/private_swap_partners/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases)) + "\n")


if __name__ == "__main__":
    main()

from collections import Counter, deque
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from


def color(graph):
    colors = {}
    for start in graph:
        if start in colors:
            continue
        queue = deque([start])
        colors[start] = 0
        while queue:
            a = queue.popleft()
            for b in graph[a]:
                if b not in colors:
                    colors[b] = 1 - colors[a]
                    queue.append(b)
                elif colors[a] == colors[b]:
                    return None
    return colors


def analyze(states, rows, groups, trace, switched):
    slot_a = 83 * len(states)
    root = roots_from(trace, slot_a + 2)
    state_id = {cell: i for i, cell in enumerate(states)}

    def node(n, t, post=False):
        return 83 * (state_id[n, t] + post) + rows[n][t]

    post = {root(node(n, t, True)) for n, t in states if t < len(rows[n])}
    active = {root(node(*group[0])) for group in groups}
    if switched:
        active.update((root(slot_a), root(slot_a + 1)))
    graph = {head: set() for head in sorted(post)}
    max_local = []
    for i, (n, t) in enumerate(states):
        local = [root(83 * i + c) for c in range(83)]
        present = sorted(post.intersection(local))
        if len(present) > len(max_local):
            max_local = [[n, t + 1, local.index(h), h] for h in present]
        for a, b in combinations(present, 2):
            graph[a].add(b)
            graph[b].add(a)
    coloring = color(graph)
    return dict(vertices=len(graph), edges=sum(map(len, graph.values())) // 2,
                overlap=sorted(post & active), max_local=max_local,
                bipartite=coloring is not None)


def main():
    files = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
             "experiments/previous_eye_global/result.json", "experiments/common_destination/result.json"]
    corpus, policies, switched, common = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    states = [(n, t) for n, row in rows.items() for t in range(len(row) + 1)]
    # Two destinations can coexist in a deck and must then receive opposite colors.
    # Simulate two read heads, each swapping with its corresponding hidden slot.
    deck = [0, 1, 2, 3]
    for read in [0, 1, 1, 0]:
        card = deck[read]
        deck[read], deck[read + 2] = deck[read + 2], deck[read]
        assert deck.index(card) == read + 2
    assert color({2: {3}, 3: {2}}) == {2: 0, 3: 1}
    assert color({0: {1, 2}, 1: {0, 2}, 2: {0, 1}}) is None
    groups = {p["name"]: p["groups"] for p in policies["policies"]}
    cases = [analyze(states, rows, groups["full139"], case["trace"], True)
             for case in switched["cases"]]
    repairs = {name: analyze(states, rows, groups[name], common["policies"][name]["control"]["trace"], False)
               for name in ("P4", "P4_data")}
    print(Counter((c["bipartite"], bool(c["overlap"]), len(c["max_local"])) for c in cases))
    print(repairs)
    files += ["experiments/two_destinations/" + f for f in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, cases=cases, repairs=repairs)) + "\n")


if __name__ == "__main__":
    main()

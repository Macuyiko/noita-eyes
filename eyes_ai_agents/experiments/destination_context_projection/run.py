from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.switch_decoder.run import roots_from
from experiments.seam_destination_propagation.run import colors


def digits(card):
    return card // 25, card // 5 % 5, card % 5


def project(events, edges, mask):
    nodes = sorted({p for p, _ in events})
    index = {node: i for i, node in enumerate(nodes)}
    context = {}
    ties = []
    for slot, key in events:
        projected = tuple(value for i, value in enumerate(key) if mask >> i & 1)
        first = context.setdefault(projected, index[slot])
        ties.append((first, index[slot], None))
    root = roots_from(ties, len(nodes))
    vertices = {root(i) for i in range(len(nodes))}
    relation = {tuple(sorted((root(index[a]), root(index[b])))) for a, b in edges}
    bins = colors(vertices, relation)
    return dict(mask=mask, contexts=len(context), components=len(vertices),
                survives=bins is not None)


def main():
    assert not project([(0, (0,)), (1, (0,))], [(0, 1)], 1)["survives"]
    assert project([(0, (0,)), (1, (1,))], [(0, 1)], 1)["survives"]
    files = ["data/corpus.json", "experiments/seam_slot_feedback/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = corpus["full"]
    assert sum(map(len, rows.values())) == 1036
    states = {(n, raw): i for i, (n, raw) in enumerate(
        (n, raw) for n in corpus["names"] for raw in range(1, len(rows[n]) + 1))}
    out = {}
    for name, branches in prior["results"].items():
        out[name] = []
        for branch in branches:
            assert branch["status"] == "OPEN"
            root = roots_from(branch["forward"]["trace"] + branch["inverse"]["trace"],
                              83 * len(states) + 2)
            events = [(root(83 * states[n, t + 1] + row[t]), digits(row[t - 1]) + digits(row[t]))
                      for n, row in rows.items() for t in range(1, len(row))]
            occupied = {slot for slot, _ in events}
            hidden = tuple(map(root, branch["hidden"]))
            assert set(hidden) <= occupied
            edges = {tuple(sorted(hidden))}
            for i in range(len(states)):
                coexist = occupied.intersection(root(83 * i + card) for card in range(83))
                edges.update(itertools.combinations(sorted(coexist), 2))
            cases = [project(events, edges, mask) for mask in range(64)]
            out[name].append(dict(cases=cases, edges=sorted(edges)))
            print(name, "survive by size", Counter(c["mask"].bit_count() for c in cases if c["survives"]),
                  "previous/current", cases[7]["survives"], cases[56]["survives"])
    files += ["experiments/destination_context_projection/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/switch_decoder/run.py", "experiments/seam_destination_propagation/run.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=out)) + "\n")


if __name__ == "__main__":
    main()

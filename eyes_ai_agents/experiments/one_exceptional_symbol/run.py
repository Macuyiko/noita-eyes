from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.involution_shuffle.run import close_inverse
from experiments.switch_decoder.run import roots_from


def scan(rows, case):
    states = {(n, t): i for i, (n, t) in enumerate(
        (n, t) for n, row in rows.items() for t in range(len(row) + 1))}
    size = 83 * len(states)
    emitted = {(n, t): 83 * states[n, t] + card
               for n, row in rows.items() for t, card in enumerate(row)}
    read0 = emitted["E4", 66]
    hidden0, hidden1 = case["hidden"]
    proof = case["forward"]["trace"] + case["inverse"]["trace"]
    history = []
    previous = None
    for _ in range(8):
        root = roots_from(proof, size + 2)
        r, h0, h1 = map(root, (read0, hidden0, hidden1))
        if len({r, h0, h1}) != 3:
            return dict(status="COLLISION", history=history)
        distinct = set()
        for base in range(0, size, 83):
            deck = {root(base + card) for card in range(83)}
            if r in deck:
                distinct.update(deck - {r})
        pairs = set()
        groups = defaultdict(list)
        for cell, pre in emitted.items():
            h, dest = root(pre), root(pre + 83)
            if h in (h0, h1) or (h == r and dest == h1) or (h in distinct and dest == h0):
                return dict(status="CONTRADICTION", cell=cell, history=history,
                            proof=proof)
            if dest == h0 and h != r:
                pairs.add(tuple(sorted((pre, read0))))
            if h == r and dest != h0:
                pairs.add(tuple(sorted((pre + 83, hidden0))))
            if h in distinct and dest != h1:
                pairs.add(tuple(sorted((pre + 83, hidden1))))
            groups[h].append(cell)
        history.append(dict(links=sorted(pairs), groups=sum(len(g) > 1 for g in groups.values())))
        partition = {frozenset(g) for g in groups.values() if len(g) > 1}
        if not pairs and partition == previous:
            return dict(status="OPEN", history=history, proof=proof)
        previous = partition
        proof += [(a, b, None) for a, b in sorted(pairs)]
        transitions = [[(states[c], states[c] + 1) for c in g] for g in groups.values() if len(g) > 1]
        result = close_inverse(83, len(states), transitions, proof)
        if result["status"] != "OPEN":
            return dict(status=result["status"], history=history, transport=result)
        proof += result["trace"]
    return dict(status="UNKNOWN_CAP", history=history)


def main():
    files = ["data/corpus.json", "experiments/seam_slot_feedback/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    results = {}
    for name in ("P4", "retained"):
        results[name] = [scan(rows, case) for case in prior["results"][name]]
        print(name, [(r["status"], [len(h["links"]) for h in r["history"]])
                     for r in results[name]], flush=True)
    files += ["experiments/one_exceptional_symbol/" + p for p in ("PLAN.md", "run.py")]
    files += ["experiments/" + p for p in ("involution_shuffle/run.py", "switch_decoder/run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, results=results),
                                               separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()

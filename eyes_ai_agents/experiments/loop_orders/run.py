from collections import defaultdict
import hashlib
import json
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def trace(mapping, card):
    chain = [card]
    while chain[-1] in mapping:
        nxt = mapping[chain[-1]]
        if nxt in chain:
            assert nxt == card
            return chain, True
        chain.append(nxt)
    return chain, False


def search(edges, names):
    outgoing = defaultdict(list)
    for i, edge in enumerate(edges):
        outgoing[edge["from"]].append((i, edge["to"], {int(x): y for x, y in edge["map"].items()}))
    cycles = {}
    longest = {}
    checks = 0
    for panel in names:
        paths = [(panel, (), {c: c for c in range(83)})]
        seen = set()
        for depth in range(1, 4):
            next_paths = []
            for current, indices, mapping in paths:
                for i, target, move in outgoing[current]:
                    checks += 1
                    if checks > 200000:
                        return dict(status="UNKNOWN_CAP", cycles=cycles, longest=longest, checks=checks)
                    hit = {a: move[b] for a, b in mapping.items() if b in move}
                    if not hit:
                        continue
                    path = indices + (i,)
                    if target == panel:
                        key = tuple(sorted(hit.items()))
                        if key not in seen:
                            seen.add(key)
                            for start in hit:
                                chain, closed = trace(hit, start)
                                witness = dict(path=path, panel=panel, cards=chain)
                                if closed:
                                    cycles.setdefault(len(chain), witness)
                                elif len(chain) > len(longest.get("cards", [])):
                                    longest = witness
                    if depth < 3:
                        next_paths.append((target, path, hit))
            paths = next_paths
    return dict(status="COMPLETE", cycles=cycles, longest=longest, checks=checks,
                exponent_divisor=lcm(*cycles))


def main():
    assert trace({0: 1, 1: 2, 2: 0}, 0) == ([0, 1, 2], True)
    assert trace({0: 1, 1: 2}, 0) == ([0, 1, 2], False)
    files = ["data/corpus.json", "experiments/commuting_panel_loops/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    assert sum(map(len, corpus["full"].values())) == 1036
    output = {name: search(case["edges"], corpus["names"]) for name, case in prior["policies"].items()}
    for name, result in output.items():
        print(name, result["status"], sorted(result["cycles"]), result["longest"],
              result.get("exponent_divisor"), result["checks"])
    files += ["experiments/loop_orders/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, policies=output)) + "\n")


if __name__ == "__main__":
    main()

import bisect
import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def exclude(data, deck, ranks, limit):
    nodes = 0

    def visit(assigned, frontiers):
        nonlocal nodes
        if nodes >= limit:
            return None
        nodes += 1
        labels = sorted(assigned)
        decks = []
        pending = {}
        for p, (row, t, start) in enumerate(frontiers):
            positions = list(start)
            while t < len(row):
                c = row[t]
                pivot = positions.index(0)
                index = bisect.bisect_left(labels, c)
                floor = assigned[labels[index - 1]] if index > 0 else 0
                ceil = assigned[labels[index]] if index < len(labels) else 8
                if c not in assigned and floor != ceil:
                    options = {offset for offset in range(floor, ceil + 1)
                               if pivot not in ranks[c + offset]}
                    pending[c] = options & pending[c] if c in pending else options
                    if not pending[c]:
                        return True
                    break
                x, y = ranks[c + assigned.get(c, floor)]
                x, y = sorted((x, y), key=positions.__getitem__)
                if positions[x] == 0:
                    return True
                positions[pivot], positions[y], positions[x] = positions[y], positions[x], 0
                t += 1
            if t < len(row):
                decks.append((row, t, positions))
        if not pending:
            return False
        c = min(pending, key=lambda k: len(pending[k]))
        for choice in sorted(pending[c], reverse=True):
            result = visit(assigned | {c: choice}, decks)
            if result is not True:
                return result
        return True

    return visit({}, [(row, 0, [deck.index(c) for c in range(14)]) for row in data]), nodes


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    primary = (HERE / "fixed_deck.json").read_bytes()
    full = json.loads(raw)["full"]
    body = [row[1:] for row in full.values()]
    rank = {
        "lex": [(a, b) for a in range(14) for b in range(a + 1, 14)],
        "colex": [(a, b) for b in range(14) for a in range(b)],
    }
    checked = {}
    for mode, cases in json.loads(primary)["target"].items():
        checked[mode] = []
        for branch, case in enumerate(cases):
            if case["status"] != "excluded":
                continue
            status, nodes = exclude(body, case["deck"], rank[mode], 300000)
            assert status is True
            checked[mode].append([branch, nodes])
    payload = {"corpus_sha256": hashlib.sha256(raw).hexdigest(),
               "primary_sha256": hashlib.sha256(primary).hexdigest(),
               "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open",
               "total_monotone_charts": math.comb(91, 8),
               "checked": checked}
    (HERE / "recheck.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print("All original complete exclusions independently reproduced.", checked)


if __name__ == "__main__":
    main()

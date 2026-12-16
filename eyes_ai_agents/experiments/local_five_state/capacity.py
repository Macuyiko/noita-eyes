"""Construct a five-state 37-input cipher attaining the reverse-loss bound."""
import json
from collections import Counter
from itertools import permutations
from pathlib import Path


def construct():
    pairs = ((0, 3), (1, 4))
    triple = ((0, 3), (1, 3), (2, 4))
    templates = [[((s+k) % 5, (t+k) % 5) for s, t in edges]
                 for edges, copies in ((pairs, 12), (triple, 3))
                 for _ in range(copies) for k in range(5)]
    templates.extend([
        [(0, 3), (2, 1)], [(1, 4), (2, 3)], [(2, 4), (3, 0)], [(3, 1), (4, 0)],
        [(0, 4), (1, 4), (3, 2)], [(0, 3), (1, 2), (4, 2)],
        [(0, 2), (3, 1), (4, 1)], [(1, 3), (2, 0), (4, 0)],
    ])
    assert len(templates) == 83
    table = [[x, s, t] for x, pairs in enumerate(templates) for s, t in pairs]
    assert Counter(s for _, s, _ in table) == Counter(t for _, _, t in table) == dict.fromkeys(range(5), 37)
    cells = {(s, t): [x for x, a, b in table if (a, b) == (s, t)]
             for s in range(5) for t in range(5)}
    readout = [[] for _ in range(5)]
    moves = []
    for _ in range(37):
        move = next(p for p in permutations(range(5)) if all(cells[s, t] for s, t in enumerate(p)))
        for s, t in enumerate(move):
            readout[s].append(cells[s, t].pop())
        moves.append(move)
    assert not any(cells.values())
    return {"table": table, "readout": readout, "permutations": moves}


if __name__ == "__main__":
    Path(__file__).with_name("capacity.json").write_text(json.dumps(construct(), indent=2), encoding="utf-8")

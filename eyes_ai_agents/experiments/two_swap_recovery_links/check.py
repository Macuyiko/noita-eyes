import hashlib
import json
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path):
    return json.loads((ROOT / path).read_bytes())


def validate_shortcuts():
    rng = random.Random(408)
    for _ in range(128):
        size = 9
        hidden = rng.randrange(size)
        active = list(set(range(size)) - {hidden})
        extra = {h: rng.sample([c for c in active if c != h], 2) for h in active}
        sequence = rng.choices(active, k=256)
        deck = list(range(size))
        row = []
        for h in sequence:
            row.append(deck[h])
            deck[h], deck[hidden] = deck[hidden], deck[h]
            a, b = extra[h]
            deck[a], deck[b] = deck[b], deck[a]
        for t, (x, a, b) in enumerate(zip(row, row[1:], row[2:])):
            assert (x == b) == (sequence[t + 1] == sequence[t + 2])
            if t + 3 == len(row) or x in (a, b):
                continue
            p, q = extra[sequence[t + 2]]
            source = sequence[t + 1]
            after = {p: q, q: p}.get(source, source)
            assert (x == row[t + 3]) == (after == sequence[t + 3])
    print("PASS: lag-two and lag-three constraints on planted physical decks")


def check_result():
    report = load("experiments/two_swap_recovery_links/result.json")
    for path, digest in report["hashes"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    rows = {n: r[1:] for n, r in load("data/corpus.json")["full"].items()}
    groups = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]["groups"]
    for part in ("prefix", "full"):
        result = report[part]
        print(part, result["status"], result.get("reason"))
        if result["status"] != "sat":
            continue
        word = {}
        for n, row in rows.items():
            deck = list(range(83))
            h0 = result["hidden"]
            active = set(result["used"])
            word[n] = []
            for c in row:
                h = deck.index(c)
                if h not in active:
                    break
                assert h != h0
                a, b = result["extra"][h]
                assert not {a, b} & {h, h0}
                word[n].append(h)
                deck[h], deck[h0] = deck[h0], deck[h]
                deck[a], deck[b] = deck[b], deck[a]
        expected = {n: w[:36] for n, w in word.items()} if part == "prefix" else word
        assert expected == result["word"]
        assert all(len({expected[n][t] for n, t in group if t < len(expected[n])}) <= 1 for group in groups)
        print("active heads", len(result["used"]), "coverage", {n: len(w) for n, w in word.items()})


if __name__ == "__main__":
    validate_shortcuts()
    if (HERE / "result.json").exists():
        check_result()

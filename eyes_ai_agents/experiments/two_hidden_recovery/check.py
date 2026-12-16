import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())


def replay(rows, result, width, seam=False):
    hidden = result["hidden"]
    assert len(set(hidden)) == 2 and all(0 <= x < width for x in hidden)
    snapshots = {}
    decoded = {}
    for n, row in rows.items():
        deck = list(range(width))
        decoded[n] = []
        for t, card in enumerate(row):
            if seam and n in ("E4", "E5") and t in (66, 67, 68):
                snapshots[n, t] = deck[:]
            slot = deck.index(card)
            assert slot not in hidden
            decoded[n].append(slot)
            dst, a, b = result["updates"][str(slot)]
            assert dst in hidden and 0 <= a <= b < width
            assert not {a, b} & {slot, dst}
            deck[slot], deck[dst] = deck[dst], deck[slot]
            deck[a], deck[b] = deck[b], deck[a]
    assert decoded == result["words"]
    if seam:
        a, b = decoded["E4"][67], decoded["E5"][68]
        x, y = hidden
        da, ap, aq = result["updates"][str(a)]
        db, bp, bq = result["updates"][str(b)]
        assert da == db == y and a != b
        assert result["updates"][str(decoded["E4"][66])][0] == x
        assert ap != aq and bp != bq
        assert (x in (ap, aq)) != (x in (bp, bq))
        assert snapshots["E4", 67][y] == 38
        assert snapshots["E4", 67][b] == 62
    return decoded


report = load("experiments/two_hidden_recovery/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
fixture = report["fixture"]
replay(fixture["rows"], fixture["witness"], 7)
rows = {n: row[1:] for n, row in load("data/corpus.json")["full"].items()}
groups = next(p["groups"] for p in load("experiments/xgak_policy_closure/result.json")["policies"]
              if p["name"] == "full139")
split, = [a for a in load("experiments/single_group_repairs/result.json")["answers"]
          if a["common"]["status"] == "NO_COLLISION"]
groups = [g for i, g in enumerate(groups) if i != split["group"]] + split["parts"]
for key in ("pair", "full"):
    case = report[key]
    if case["status"] == "sat":
        selected = {n: rows[n] for n in case["words"]}
        assert set(selected) == ({"E4", "E5"} if key == "pair" else set(rows))
        decoded = replay(selected, case, 83, seam=True)
        assert all(len({decoded[n][t] for n, t in group if n in decoded}) <= 1 for group in groups)
    print(key, case["status"], case.get("reason"))
print("PASS: independent physical replay of all saved keys")

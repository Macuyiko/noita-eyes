import itertools
import json
import re
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_tied_recovery"
sys.path.insert(0, str(PREV))

from check import WINDOWS, check_set, read, sha


def signature(word, kind):
    next_at = {}
    after = []
    for i in reversed(range(len(word))):
        after.append(next_at.get(word[i]) if word[i] else None)
        next_at[word[i]] = i
    return tuple(kind[x] for x in word), tuple(reversed(after))


def exhaustive():
    kind = (0, 1, 1, 2)
    permutations = ((0, 1, 2, 3), (0, 2, 1, 3))
    total = 0
    positive = 0
    for length in range(1, 6):
        classes = {word: signature(word, kind)
                   for word in itertools.product(range(len(kind)), repeat=length)}
        for word, sig in classes.items():
            compatible = {tuple(rename[x] for x in word) for rename in permutations}
            for peer, peer_sig in classes.items():
                accepted = sig == peer_sig
                assert accepted == (peer in compatible)
                positive += accepted
                total += 1
    return {"word_pairs": total, "accepted": positive}


def reverse_replay(record, recipe, ciphertext):
    deck = record["deck"][:]
    for code in record["word"]:
        h, t, s = 2 * code + 1, 2 * code + 2, recipe[code]
        deck[t], deck[h], deck[s] = deck[h], deck[s], deck[t]
    for symbol, expected in zip(reversed(ciphertext), reversed(record["word"]), strict=True):
        t = deck.index(symbol)
        assert t >= 2 and t % 2 == 0
        code = (t - 2) // 2
        assert code == expected
        h, s = t - 1, recipe[code]
        deck[h], deck[s], deck[t] = deck[t], deck[h], deck[s]
    assert deck == record["deck"]


def main():
    path = HERE / "result.json"
    result = read(path)
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    rows = read(ROOT / "data/corpus.json")["full"]
    assert sum(map(len, rows.values())) == 1036
    parent = read(HERE.parent / "three_slot_three_attachments/witness.json")
    recipe = parent["recipe"]
    truth = read(PREV / "result.json")["cases"][1]["source"]
    expected_names = (("h2", [1]), ("h3", [2]), ("h23", [1, 2]))
    assert list(result["cases"]) == [g for g, _ in expected_names]
    output = {"status": "PASS", "result_sha256": sha(path), "exhaustive": exhaustive(), "cases": {}}
    joined = {}
    for name, indices in expected_names:
        case = result["cases"][name]
        assert case["policies"] == indices
        panels = {p for k in indices for p, _ in WINDOWS[k][:2]}
        assert "panels" in case["pinned"]
        assert ("eyes" in case) == ("panels" in case["blind"])
        planted = {p: {"word": truth["words"][p], "deck": truth["decks"][p]} for p in panels}
        source = {p: truth["bodies"][p] for p in panels}
        entry = output["cases"][name] = {"planted": check_set(planted, recipe, source, indices)}
        for tag in ("pinned", "blind", "eyes"):
            entry[tag] = {"status": "UNRUN"}
            if tag not in case:
                continue
            row = case[tag]
            log = HERE / (name + "_" + tag + ".log")
            assert sha(log) == row["log_sha256"]
            native = log.read_text(encoding="utf-8")
            assert re.findall(r"^status: (\w+)", native, re.M) == [row["status"]]
            launch = re.search(r"Starting search at ([\d.]+)s with (\d+) workers", native)
            entry[tag] = {"status": row["status"],
                          "native_search_launch": float(launch[1]) if launch else None,
                          "workers": int(launch[2]) if launch else None}
            if "panels" in row:
                expected = {p: rows[p][3:] for p in panels} if tag == "eyes" else source
                entry[tag].update(check_set(row["panels"], recipe, expected, indices))
                if tag == "eyes":
                    combined = parent["panels"] | row["panels"]
                    check_set(combined, recipe, {p: r[3:] for p, r in rows.items()}, indices)
                    for p, record in combined.items():
                        reverse_replay(record, recipe, rows[p][3:])
                    joined[name] = {"recipe": recipe, "panels": combined, "ties": indices}
    if joined:
        witness = HERE / "witnesses.json"
        witness.write_text(json.dumps(joined, indent=2) + "\n", encoding="utf-8")
        output["witnesses_sha256"] = sha(witness)
    (HERE / "audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

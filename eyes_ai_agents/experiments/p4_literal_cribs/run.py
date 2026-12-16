import hashlib
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def bitpositions(bits):
    data = bits.to_bytes((bits.bit_length() + 7) // 8, "little")
    return [8 * i + b for i, byte in enumerate(data) for b in range(8) if byte >> b & 1]


def masks(text):
    positions = {}
    for c in set(text):
        positions[c] = int.from_bytes(bytes(x == c for x in text), "little")
    # Each byte uses one bit so shifts by 8 preserve symbol coordinates.
    cache = {}

    def equal(distance):
        if distance not in cache:
            result = 0
            for bits in positions.values():
                result |= bits & (bits >> (8 * distance))
            cache[distance] = result
        return cache[distance]

    return equal


def find(text, size, rules, equality):
    if len(text) < size:
        return []
    candidates = int.from_bytes(b"\x01" * (len(text) - size + 1), "little")
    for a, b, same in rules:
        compatible = equality(b - a) >> (8 * a)
        candidates &= compatible if same else ~compatible
        if not candidates:
            return []
    return [i // 8 for i in bitpositions(candidates)]


def rules_for(name, row, groups):
    rules = [(t + 1, t + 2, row[t] == row[t + 2]) for t in range(len(row) - 2)]
    for group in groups:
        times = sorted(t for n, t in group if n == name)
        rules.extend((times[0], t, True) for t in times[1:])
    return sorted(set(rules), key=lambda rule: (not rule[2], rule))


def main():
    assert find("abccabba", 3, [(1, 2, True)], masks("abccabba")) == [1, 4]
    assert find("abccabba", 3, [(0, 2, True)], masks("abccabba")) == []
    files = ["data/corpus.json", "experiments/lag_two_heads/result.json",
             "experiments/english_grimm_source/raw_2591.txt",
             "experiments/lumikki_rank_source/raw_collection.txt"]
    corpus, lag = [json.loads((ROOT / p).read_bytes()) for p in files[:2]]
    rows = {n: corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len, rows.values())) + len(rows) == 1036
    groups = lag["reports"]["P4/0"]["groups"]
    rules = {n: rules_for(n, row, groups) for n, row in rows.items()}
    outputs = {}
    for lang, source in zip(("en", "fi"), files[2:], strict=True):
        text = (ROOT / source).read_text(encoding="utf-8-sig")
        body = re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$", text)[1]
        text = unicodedata.normalize("NFC", body.casefold())
        for mode, plain in [("letters", "".join(c for c in text if c.isalpha())),
                            ("spaces", " ".join("".join(c if c.isalnum() else " " for c in text).split()))]:
            eq = masks(plain)
            actual = {n: find(plain, len(row), rules[n], eq) for n, row in rows.items()}
            outputs[f"{lang}/{mode}"] = actual
            print(lang, mode, {n: len(starts) for n, starts in actual.items()}, flush=True)
    files += ["experiments/p4_literal_cribs/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    (HERE / "result.json").write_text(json.dumps(dict(hashes=hashes, rules=rules, starts=outputs)) + "\n")


if __name__ == "__main__":
    main()

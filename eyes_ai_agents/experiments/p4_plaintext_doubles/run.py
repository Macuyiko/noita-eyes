from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def profile(source, lengths, observed):
    pairs = [0]
    for a, b in zip(source, source[1:]):
        pairs.append(pairs[-1] + (a == b))
    size = sum(lengths)
    spans = []
    left = 0
    for length in lengths:
        spans.append((left + 1, left + length - 1))
        left += length

    def count(start):
        return sum(pairs[start + b] - pairs[start + a] for a, b in spans)

    for start in (0, size, len(source) - size):
        block = source[start:start + size]
        assert count(start) == sum(block[i] == block[i + 1]
                                   for a, b in spans for i in range(a, b))
    independent = Counter(count(start) for start in range(0, len(source) - size + 1, size))
    all_offsets = Counter(count(start) for start in range(len(source) - size + 1))
    return dict(chars=len(source), disjoint=sorted(independent.items()),
                windows=sum(all_offsets.values()), minimum=min(all_offsets),
                at_or_below=sum(freq for value, freq in all_offsets.items() if value <= observed))


def main():
    toy = list(range(5))
    word = [0, 1, 1, 2, 3, 3, 0]
    row = []
    for h in word:
        row.append(toy[h])
        toy[h], toy[4] = toy[4], toy[h]
    assert all((row[t] == row[t + 2]) == (word[t + 1] == word[t + 2])
               for t in range(len(word) - 2))
    files = ["data/corpus.json", "experiments/english_grimm_source/raw_2591.txt",
             "experiments/lumikki_rank_source/raw_collection.txt"]
    corpus = json.loads((ROOT / files[0]).read_bytes())
    rows = [corpus["full"][n][1:] for n in corpus["names"]]
    lengths = list(map(len, rows))
    assert sum(lengths) + len(rows) == 1036
    observed = sum(a == b for row in rows for a, b in zip(row, row[2:]))
    results = {}
    for lang, filename in zip(("en", "fi"), files[1:], strict=True):
        source = (ROOT / filename).read_text(encoding="utf-8-sig")
        text = re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$", source)[1]
        text = unicodedata.normalize("NFC", text.casefold())
        letters = "".join(c for c in text if c.isalpha())
        spaces = " ".join("".join(c if c.isalnum() else " " for c in text).split())
        for mode, cleaned in [("letters", letters), ("spaces", spaces)]:
            result = profile(cleaned, lengths, observed)
            results[f"{lang}/{mode}"] = result
            print(lang, mode, "minimum", result["minimum"], "low", result["at_or_below"],
                  "of", result["windows"], "disjoint range", result["disjoint"][0], result["disjoint"][-1])
    files += ["experiments/p4_plaintext_doubles/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    report = dict(hashes=hashes, observed=observed, measured_pairs=sum(n - 2 for n in lengths),
                  profiles=results)
    (HERE / "result.json").write_text(json.dumps(report) + "\n")


if __name__ == "__main__":
    main()

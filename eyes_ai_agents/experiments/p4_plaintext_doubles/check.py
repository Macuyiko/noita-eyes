from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
report = json.loads((HERE / "result.json").read_bytes())
for path, digest in report["hashes"].items():
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
corpus = json.loads((ROOT / "data/corpus.json").read_bytes())
rows = [corpus["full"][n] for n in corpus["names"]]
lengths = [len(row) - 1 for row in rows]
total = sum(lengths)
assert report["observed"] == sum(row[t] == row[t - 2]
    for row in rows for t in range(3, len(row))) == 5
assert report["measured_pairs"] == total - 2 * len(rows)
starts = [0, *list(itertools.accumulate(lengths))[:-1]]
skip = {s for s in starts} | {s - 1 for s in starts[1:]}
for lang, path in [("en", "experiments/english_grimm_source/raw_2591.txt"),
                   ("fi", "experiments/lumikki_rank_source/raw_collection.txt")]:
    lines = (ROOT / path).read_text(encoding="utf-8-sig").splitlines()
    first, end = [i for i, line in enumerate(lines)
                  if line.startswith(("*** START OF THE PROJECT GUTENBERG", "*** END OF THE PROJECT GUTENBERG"))]
    text = unicodedata.normalize("NFC", "\n".join(lines[first + 1:end]).casefold())
    for mode in ("letters", "spaces"):
        if mode == "letters":
            s = "".join(c for c in text if c.isalpha())
        else:
            s = " ".join("".join(g) for ok, g in itertools.groupby(text, str.isalnum) if ok)
        equal = [a == b for a, b in zip(s, s[1:])]
        count = sum(equal[:total - 1])
        hist, primary = Counter(), Counter()
        for offset in range(len(s) - total + 1):
            k = count - sum(equal[offset + j] for j in skip)
            hist[k] += 1
            if offset % total == 0:
                primary[k] += 1
            if offset < len(s) - total:
                count += equal[offset + total - 1] - equal[offset]
        claimed = report["profiles"][f"{lang}/{mode}"]
        assert claimed["minimum"] == min(hist)
        assert claimed["at_or_below"] == sum(v for k, v in hist.items() if k <= 5)
        assert claimed["disjoint"] == [list(x) for x in sorted(primary.items())]
print("PASS: independent rolling counts across all four source representations")

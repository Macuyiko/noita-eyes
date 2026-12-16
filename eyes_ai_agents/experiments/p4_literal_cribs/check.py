import hashlib
import itertools
import json
from pathlib import Path
import unicodedata

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(path):
    return json.loads((root / path).read_bytes())

report = load("experiments/p4_literal_cribs/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
corpus = load("data/corpus.json")["full"]
groups = load("experiments/lag_two_heads/result.json")["reports"]["P4/0"]["groups"]
rules = {}
for n, row in corpus.items():
    rules[n] = set(map(tuple, report["rules"][n]))
    # Raw t is one above its body index. Adjacent reads preceding
    # a lag-two return are body t-2 and t-1.
    expected = {(t - 2, t - 1, row[t - 2] == row[t]) for t in range(3, len(row))}
    for group in groups:
        positions = sorted(t for panel, t in group if panel == n)
        if positions:
            expected.update((positions[0], p, True) for p in positions[1:])
    assert rules[n] == expected
for lang, file in [("en", "experiments/english_grimm_source/raw_2591.txt"),
                   ("fi", "experiments/lumikki_rank_source/raw_collection.txt")]:
    lines = (root / file).read_text(encoding="utf-8-sig").splitlines()
    a, b = [i for i, line in enumerate(lines)
            if line.startswith(("*** START OF THE PROJECT GUTENBERG", "*** END OF THE PROJECT GUTENBERG"))]
    body = unicodedata.normalize("NFC", "\n".join(lines[a + 1:b]).casefold())
    texts = {"letters": "".join(c for c in body if c.isalpha()),
             "spaces": " ".join("".join(g) for keep, g in itertools.groupby(body, str.isalnum) if keep)}
    for mode, text in texts.items():
        selected = report["starts"][f"{lang}/{mode}"]
        for n, starts in selected.items():
            assert all(all((text[start + x] == text[start + y]) == eq for x, y, eq in rules[n])
                       for start in starts)
        order = sorted(rules["E2"], key=lambda r: (not r[2], r))
        valid = [start for start in range(len(text) - len(corpus["E2"]) + 2)
                 if all((text[start + x] == text[start + y]) == eq for x, y, eq in order)]
        assert valid == selected["E2"] == []
print("PASS: independent literal E2 enumeration and all retained starts")

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
saved = json.loads((here / "result.json").read_bytes())
for filename, digest in saved["hashes"].items():
    assert sha256((root / filename).read_bytes()).hexdigest() == digest
rows = json.loads((root / "data/corpus.json").read_bytes())["full"]
for name, result in saved["results"].items():
    convention, gap, trim = name.split("_")
    assert result["status"] == "PAIR_CONTRADICTION"
    possible_ranks = set(product(range(83), repeat=2))
    for left, right, _ in result["witness"]:
        panel, t = left
        panel2, s = right
        assert panel == panel2 == "E2"
        assert t - 80 == s - 45 and int(trim) <= s - 45 < 24
        a, b, c = rows[panel][t-2:t+1]
        d, e, f = rows[panel][s-2:s+1]
        assert [c, f] == result["outputs"]

        def older_slot(x, middle):
            labels = list(range(83))
            if convention == "ring":
                labels = labels[middle+1:] + labels[:middle]
            else:
                labels.remove(middle)
            return labels.index(x)

        first = older_slot(a, b)
        second = older_slot(d, e)
        possible_ranks = {(i, j) for i, j in possible_ranks
                          if any((i - k - first) % 82 == (j - l - second) % 82
                                 for k, l in product((0, 1), repeat=2))}
    assert not possible_ranks
print("PASS: eight cases refuted by the two generating E2 ties")

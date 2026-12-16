import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
report = json.loads((here / "result.json").read_bytes())
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
for name, branches in report["results"].items():
    for branch in branches:
        pairs = branch["pairs"]
        for answer in branch["degrees"]:
            features = answer["features"]
            assert len({tuple(map(tuple, f)) for f in features}) == len(features)
            assert all(len(f) <= answer["degree"] for f in features)

            def active(key, term):
                return all(key[i] == v for i, v in term)

            if answer["status"] == "SAT":
                selected = [features[i] for i in answer["coefficients"]]
                for a, b, bit in pairs:
                    assert sum(active(a, f) != active(b, f) for f in selected) % 2 == bit
            else:
                selected = [pairs[i] for i in answer["certificate"]]
                assert sum(bit for _, _, bit in selected) % 2 == 1
                assert all(sum(active(a, f) != active(b, f) for a, b, _ in selected) % 2 == 0
                           for f in features)
        cubic = branch["degrees"][3]
        print(name, len(cubic["coefficients"]), "terms in canonical cubic witness")
print("PASS: all linear contradiction certificates and fitted color functions")

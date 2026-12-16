import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    path = HERE/"result.json"
    result = json.loads(path.read_bytes())
    assert not (HERE/"packing.json").exists()
    groups = []
    for case in result["cases"]:
        family = {}
        for i,c in enumerate(case["policies"][-1]["collisions"]):
            bars = sum(1<<j for j,_ in c["weights"])
            assert bars
            family.setdefault(bars,i)
        best = []
        rng = random.Random(935500)
        for trial in range(513):
            order = sorted(family,key=lambda mask:(mask.bit_count(),0 if trial==0 else rng.random(),family[mask]))
            covered = 0
            selected = []
            for mask in order:
                if not mask&covered:
                    covered |= mask
                    selected.append(family[mask])
            if len(selected)>len(best):
                best = selected
        groups.append(dict(certificate_indices=best,lower_bound=len(best),unique_supports=len(family)))
        print(groups[-1],flush=True)
    inputs = [path,HERE/"PACKING_PLAN.md",HERE/"packing.py"]
    saved = dict(groups=groups,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs})
    (HERE/"packing.json").write_text(json.dumps(saved,indent=2))


if __name__=="__main__":
    main()

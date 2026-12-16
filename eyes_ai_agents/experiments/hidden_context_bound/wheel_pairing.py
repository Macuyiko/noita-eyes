import itertools
import json
from pathlib import Path

import numpy as np

from bit_wheel import bits, equations, solve
from decoder import inputs
from run import HERE, SOURCE, digest
from wheel_fit import FLIP, MOD, nullspace, plant


def closure(rows, ties, known=None, flip=FLIP):
    states = bits(rows, flip)
    mat = equations(states, ties, 2, False, True)
    for i in (flip, MOD + flip):
        mat.append([int(j == i) for j in range(2*MOD)])
    initial = len(mat)
    mixed = []
    for group in ties:
        phases = {}
        for p, i in group:
            x, b = states[p, i-1]
            y, c = states[p, i]
            form = [0] * (2*MOD)
            form[x + b*MOD] -= 1
            form[y + c*MOD] += 1
            phases.setdefault(b, form)
        if len(phases) == 2:
            mixed.append([phases[0], phases[1]])
    support = np.asarray(mixed, dtype=np.int32)
    additions = []
    while True:
        basis = nullspace(mat)
        signature = (support @ basis.T) % MOD
        new = []
        for a, b in itertools.combinations(range(len(mixed)), 2):
            equal = np.all(signature[a] == signature[b], axis=1)
            if equal[0] == equal[1]:
                continue
            j = int(equal[0])
            row = support[a, j] - support[b, j]
            new.append(row.tolist())
            additions.append([a, b, j])
        if not new:
            break
        mat.extend(new)
        if known is not None:
            assert not np.any((np.asarray(new) @ np.asarray(known)) % MOD)
    out = solve(mat, 2)
    if known is not None:
        assert "collision" not in out
    return dict(mixed_classes=len(mixed), initial_rows=initial, derived=additions, **out)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    ties = inputs()["0_repeat_(11, 11)"]
    p, known = plant(rows, ties)
    cases = dict(plant=closure(p, ties, known["key"]), target=closure(rows, ties))
    prior = HERE / "bit_wheel.json"
    surviving = json.loads(prior.read_bytes())["total_checks"]
    policies = [dict(cases=r["cases"], flip=r["flip"],
                     **closure(rows, inputs()[r["cases"][0]], flip=r["flip"]))
                for r in surviving if "collision" not in r]
    receipt = dict(hashes={f.name: digest(f) for f in
                  (SOURCE, prior, Path(__file__), HERE / "wheel_fit.py", HERE / "wheel_projected.json",
                   HERE / "WHEEL_FIT_PLAN.md")}, cases=cases, policies=policies)
    (HERE / "wheel_pairing.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print([(r["cases"][0], r["flip"], len(r["derived"]), r.get("collision")) for r in policies])
    print({k: (v["mixed_classes"], len(v["derived"]), v["rank"], v.get("collision"))
           for k, v in cases.items()})


if __name__ == "__main__":
    main()


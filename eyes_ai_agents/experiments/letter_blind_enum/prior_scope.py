"""Check that the six N1048 trigger formulas are inside this experiment's action forms."""
import importlib.util
import json
from pathlib import Path

import ref

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("n1048", HERE.parent / "r3_direct_test" / "run.py")
n1048 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n1048)
ops = ref.load_ops()
index = {tuple(g): i for i, g in enumerate(ops)}
names = json.loads((HERE / "ops.json").read_text())["names"]
found = {}
for gname in n1048.G_NAMES:
    for s in n1048.STRIDES:
        g = n1048.build_G(gname, s)          # N1048 composes P o G with compose_perm(P, G)[x] = P[G[x]]
        a = ref.rot(s)
        ainv = ref.rot(-s % 83)
        forms = {0: tuple(g),
                 1: tuple(ainv[g[i]] for i in range(83)),      # g = A o X  ->  X = A^-1 o g
                 2: tuple(g[ainv[i]] for i in range(83))}      # g = X o A  ->  X = g o A^-1
        hit = [(form, names[index[x]]) for form, x in forms.items() if x in index]
        assert hit, (gname, s)
        found.setdefault(gname, set()).update(hit)
for gname, hits in found.items():
    print(gname, sorted(hits)[:4])
print("all six N1048 formulas at strides 37..46 are covered")

import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
def load(p):
    return json.loads((root / p).read_bytes())

report = load("experiments/seam_swap_budget/result.json")
for path, digest in report["hashes"].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest
rows = load("data/corpus.json")["full"]
prior = load("experiments/relative_support_gap/result.json")["answers"]
for name, outcomes in report["results"].items():
    item, = prior[name]
    n, m, d, lo, hi, start, stop = item["windows"]
    t, = item["gaps"]
    h, a = rows[n][t - 1], rows[n][t]
    before = dict(zip(rows[n][lo:hi], rows[m][lo + d:hi + d]))
    after = dict(zip(rows[n][start:stop], rows[m][start + d:stop + d]))
    assert (h, a) == (26, 79) and before[79] == 19 and after[26] == 73
    assert before[38] == after[62] == 8
    assert before[78] == 75 and after[78] == 70
    # With a simple E4 swap, E5 must swap 62 with 38.
    # It must also move 78 and 79. Neither can be its hidden-swap
    # head, and 78 cannot be paired with 79 because 75 != 73.
    assert rows[m][t + d] == 9 and 9 not in (before[78], before[79])
    for outcome in outcomes:
        if outcome["status"] != "sat":
            continue
        op_a, op_b = outcome["operations"]
        for op, cap, total in zip((op_a, op_b), outcome["caps"], outcome["swaps"], strict=True):
            assert all(op[op[i]] == i for i in range(83))
            assert total == sum(i != c for i, c in enumerate(op)) // 2
            assert cap is None or total <= cap
        old_a, old_b = list(range(83)), outcome["deck_b"]
        assert sorted(old_b) == old_a
        assert old_b[h] == rows[m][t + d - 1]
        assert old_a[op_a[h]] == rows[n][t]
        assert old_b[op_b[h]] == rows[m][t + d]
        assert all(old_b[x] == y for x, y in before.items())
        next_a = [old_a[i] for i in op_a]
        next_b = [old_b[i] for i in op_b]
        post = dict(zip(next_a, next_b))
        assert all(post[x] == y for x, y in after.items())
print("PASS: every local witness and the asymmetric raw lower bounds")

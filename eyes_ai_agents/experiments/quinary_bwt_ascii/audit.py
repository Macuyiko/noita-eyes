"""Independent backward LF census and literal planted plaintext recovery."""
import hashlib
import json
import random
import re
from itertools import permutations, product
from pathlib import Path

import numpy as np
from numba import njit


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/raw_2591.txt"
ORDERS = np.array(list(permutations(range(6))), dtype=np.int64)
LAYOUTS = list(product(permutations(range(3)), (False, True)))
NAMES = list(permutations(range(5), 2))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def expand(row, layout):
    axes, rev = LAYOUTS[layout]
    represented = [[int(d) for d in np.base_repr(x, base=5).zfill(3)] for x in row]
    if rev:
        represented.reverse()
    return np.array([p[i] for p in represented for i in axes], dtype=np.int64)


@njit
def accepted(col, order, naming, incoming):
    n = len(col)
    frequency = np.zeros(6, dtype=np.int64)
    for x in col:
        frequency[x] += 1
    frequency[5] = 1
    start = np.empty(6, dtype=np.int64)
    pos = 0
    for x in order:
        start[x] = pos
        pos += frequency[x]
    marker = start[5]
    seen = start.copy()
    lf = np.empty(n, dtype=np.int64)
    for i, x in enumerate(col):
        lf[i] = seen[x]
        seen[x] += 1
    result = 0
    for k in range(n+1):
        retained = incoming & ~result
        if retained == 0:
            break
        row = marker
        middle = 0
        for at in range(n-1, -1, -1):
            if row == k:
                retained = 0
                break
            i = row - (row > k)
            x = col[i]
            if at % 3 == 1:
                middle = x
            elif at % 3 == 0:
                for bit in range(len(naming)):
                    if retained & (1 << bit):
                        high, next_high = naming[bit]
                        if x == high or (x == next_high and middle == high):
                            retained &= ~(1 << bit)
                if retained == 0:
                    break
            row = lf[i]
        if row == k:
            result |= retained
    return result


def exhaustive(rows):
    names = np.array(NAMES, dtype=np.int64)
    counts = [0] * 9
    keys = {str(n): set() for n in (7, 8, 9)}
    for layout in range(len(LAYOUTS)):
        streams = [expand(p, layout) for p in rows]
        for ri, order in enumerate(ORDERS):
            active = (1 << len(NAMES)) - 1
            for i, col in enumerate(streams):
                active = int(accepted(col, order, names, active))
                if not active:
                    break
                counts[i] += active.bit_count()
                if i >= 6:
                    keys[str(i+1)].update((layout, ri, *pair) for bit, pair in enumerate(NAMES)
                                          if active & (1 << bit))
    return counts, {n: values for n, values in keys.items() if values}


def literal_inverse(col, marker, order):
    last = list(col)
    last.insert(marker, 5)
    rank = {x: i for i, x in enumerate(order)}
    stable = sorted(range(len(last)), key=lambda t: rank[last[t]])
    row = marker
    out = []
    for _ in col:
        row = stable[row]
        if row == marker:
            return None
        out.append(last[row])
    assert stable[row] == marker
    return out


def ascii_text(stream, direction_of_value):
    if stream is None:
        return None
    decoded = [direction_of_value.index(x) for x in stream]
    codes = [32 + 25*a + 5*b + c for a, b, c in zip(decoded[::3], decoded[1::3], decoded[2::3], strict=True)]
    if any(x > 126 for x in codes):
        return None
    return "".join(chr(x) for x in codes)


def check_plant(case, start):
    layout, order, names = case["key"]
    rank = ORDERS[order].tolist()
    assert case["key_sha256"] == sha(json.dumps(case["key"], separators=(",", ":")).encode())
    klass = (layout, order, names[4], names[3])
    assert all(klass in set(map(tuple, case["shared_classes"][str(n)])) for n in (7, 8, 9))
    source = re.sub(r"[^ -~]+", " ", PROSE.read_text(encoding="utf-8-sig"))
    compared = 0
    markers = []
    printable_counts = []
    for i, (panel, text, marker) in enumerate(zip(case["rows"], case["plaintext"], case["marker_positions"], strict=True)):
        assert len(panel) == len(text) and source[start:start+len(panel)] == text
        start += len(panel)
        col = expand(panel, layout).tolist()
        decoded = [ascii_text(literal_inverse(col, k, rank), names)
                   for k in range(len(col)+1)]
        exact = [k for k, decoded_text in enumerate(decoded) if decoded_text == text]
        assert exact == [marker]
        if i >= 7:
            markers.append(marker)
            printable_counts.append(sum(decoded_text is not None for decoded_text in decoded))
            compared += len(text)
    return {"exact_reserved_characters": compared, "reserved_marker_indices": markers,
            "printable_reserved_marker_counts": printable_counts}


def main():
    payload = (HERE / "result.json").read_bytes()
    record = json.loads(payload)
    cases = record["cases"]
    for path in (CORPUS, PROSE, HERE/"run.py", HERE/"scan.cpp", HERE/"scan", HERE/"native.log"):
        assert record["hashes"][path.name] == sha(path.read_bytes())
    raw = json.loads(CORPUS.read_bytes())
    eyes = [raw["full"][name] for name in raw["names"]]
    assert cases["eyes-0"]["rows"] == eyes and cases["eyes-1"]["rows"] == [r[1:] for r in eyes]
    assert sum(map(len, eyes)) == 1036 and set(sum(eyes, [])) == set(range(83))
    fixed = {r[0] for r in eyes} | {66, 5}
    permuted = sorted(set(range(83))-fixed)
    # Validate the actual global bijection and anchor preservation directly.
    seen = dict(zip(sum(eyes, []), sum(cases["control-0"]["rows"], []), strict=True))
    assert set(seen) == set(seen.values()) == set(range(83))
    random.Random(112900).shuffle(permuted)
    assert [seen[x] for x in sorted(set(range(83))-fixed)] == permuted
    assert all(seen[x] == x for x in fixed)
    assert [[seen[x] for x in row] for row in eyes] == cases["control-0"]["rows"]
    assert cases["control-1"]["rows"] == [r[1:] for r in cases["control-0"]["rows"]]
    checks = {}
    for name, case in cases.items():
        totals, keys = exhaustive(case["rows"])
        assert totals == case["cumulative"]
        assert keys == {i: set(map(tuple, v)) for i, v in case.get("shared_classes", {}).items()}
        check = {"cumulative": totals}
        if name.startswith("plant"):
            check.update(check_plant(case, 55_000 if name.endswith("0") else 95_000))
        checks[name] = check
        print(name, check, flush=True)
    receipt = dict(status="PASS", result_sha256=sha(payload), cases=checks,
                   audit_sha256=sha(Path(__file__).read_bytes()))
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

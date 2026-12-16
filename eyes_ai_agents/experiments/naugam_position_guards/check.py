import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / "naugam_reference_solver"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def advance(deck, c, d, s):
    n = len(deck)
    h = deck.index(c)
    j = (h + d) % n
    origin = list(range(n))
    origin[h], origin[j] = origin[j], origin[h]
    mapping = [origin[(q - s) % n] for q in range(n)]
    return [deck[q] for q in mapping], h, mapping


def tiny():
    permutations = list(itertools.permutations(range(5)))
    checks = 0
    for left, right in itertools.product(permutations, repeat=2):
        for c in range(5):
            a, ha, ma = advance(left, c, 2, 1)
            b, hb, mb = advance(right, c, 2, 1)
            old = [x != y for x, y in zip(left, right)]
            expected = {q for q, (x, y) in enumerate(zip(ma, mb)) if x != y or old[x]}
            assert all(q in expected or a[q] == b[q] for q in range(5))
            assert ha == hb or (old[ha] and old[hb])
            checks += 1
    return checks


def main():
    result = read(HERE / "result.json")
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    schema = read(BASE / "control_schema.json")
    source = read(BASE / "source.json")
    known = (HERE / "known.bin").read_bytes()
    assert known[:schema["variables"] + 1] == (BASE / "control_known.bin").read_bytes()
    clauses = []
    for path, header in [(BASE / "control.cnf", True), (HERE / "extra.cnf", False)]:
        count = 0
        with path.open() as stream:
            if header:
                next(stream)
            for line in stream:
                row = list(map(int, line.split()))
                assert row.pop() == 0
                assert any(bool(known[abs(v)]) == (v > 0) for v in row)
                count += 1
        clauses.append(count)
    assert clauses == [schema["clauses"], result["added_clauses"]]
    traces = read(HERE / "traces.json")
    groups = {panel: [r for r in traces if r["panel"] == panel] for panel in {r["panel"] for r in traces}}
    for panel, records in groups.items():
        row, key = source["rows"][panel], source["key"]
        actual, first, _ = advance(key, row[0], 33, 8)
        assert first == source["words"][panel][0]
        virtual = [key[(q - 8) % 83] for q in range(83)]
        mask = {q for q in range(83) if actual[q] != virtual[q]}
        for raw, record in enumerate(records, 1):
            assert record["raw"] == raw and record["possible_difference"] == sorted(mask)
            a, ha, ma = advance(actual, row[raw], 33, 8)
            b, hb, mb = advance(virtual, row[raw], 33, 8)
            assert ha == record["actual_head"] == source["words"][panel][raw] and hb == record["reference_head"]
            assert all(q in mask or actual[q] == virtual[q] for q in range(83))
            mask = {q for q, (x, y) in enumerate(zip(ma, mb)) if x != y or x in mask}
            actual, virtual = a, b
    probes = read(HERE / "probes.json")
    differences = []
    counts = dict(new_conflicts=0, baseline_conflicts=0, new_root_literals=0, new_head_literals=0)
    qualified = False
    for question, base, guarded in zip(probes, *(a["probes"] for a in result["arms"]), strict=True):
        if not question["damaged"]:
            assert not base["conflict"] and not guarded["conflict"]
            assert all(bool(known[abs(v)]) == (v > 0) for arm in [base, guarded] for field in ["root", "heads"] for v in arm[field])
        if base["conflict"]:
            assert guarded["conflict"]
            counts["baseline_conflicts"] += 1
        elif guarded["conflict"]:
            counts["new_conflicts"] += 1
            qualified |= question["damaged"] and question["size"] <= 16
        else:
            new = {}
            for field, metric in [("root", "new_root_literals"), ("heads", "new_head_literals")]:
                assert set(base[field]) <= set(guarded[field])
                new[field] = sorted(set(guarded[field]) - set(base[field]))
                counts[metric] += len(new[field])
            if any(new.values()):
                differences.append(dict(order=question["order"], size=question["size"], damaged=question["damaged"], **new))
            qualified |= bool(new["root"]) and not question["damaged"] and question["size"] <= 16
    audit = dict(counts=counts, differences=differences, practical_signal=qualified, reference_panel_steps=len(traces),
                 tiny_checks=tiny(), clauses_checked=clauses, result_sha256=sha(HERE / "result.json"))
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(audit)


if __name__ == "__main__":
    main()

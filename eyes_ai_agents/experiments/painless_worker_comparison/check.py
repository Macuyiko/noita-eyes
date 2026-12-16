import json
import re

from run import HERE, IMAGE, ROOT, sha


result = json.loads((HERE / "result.json").read_bytes())
assert all(sha(ROOT / path) == digest for path, digest in result["hashes"].items())
proof_receipt = ROOT / "experiments/landing_skip_binary_proof/windows.json"
proof = json.loads(proof_receipt.read_bytes())
hard = "experiments/landing_skip_conditioned_rank/caph1_10_1.cnf"
assert proof["verdict"]["status"] == "VERIFIED_UNSAT"
assert proof["hashes"][hard] == result["hashes"][hard]
summary = []
for row, (case, workers) in zip(result["rows"], [
    ("smoke", 1), ("plant", 1), ("smoke", 16), ("plant", 16), ("hard", 1), ("hard", 16)
], strict=True):
    assert (row["case"], row["workers"]) == (case, workers)
    log = HERE / f"{case}-{workers}.log"
    assert sha(log) == row["log_sha256"]
    raw = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8", errors="replace"))
    expected = "SATISFIABLE" if case == "smoke" else "UNSATISFIABLE"
    assert re.findall(r"^s (\w+)$", raw, re.M) == [expected] == [row["verdict"]]
    assert f"input.cnf : /case.cnf; c: {workers}; t: {60 if case == 'hard' else 10};" in raw
    assert IMAGE in row["command"]
    if case == "smoke":
        model = set(map(int, re.search(r"^v ([\d -]+)$", raw, re.M)[1].split()))
        for line in (HERE / "smoke.cnf").read_text().splitlines()[1:]:
            assert model.intersection(map(int, line.split()[:-1]))
    if case == "hard":
        assert "Successfully parsed 7733 clauses (filtered out: 0) with 1711 variables" in raw
        counters = [(int(i), int(c), int(d)) for i, c, d in re.findall(
            r"^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*(\d+)\s*\|", raw, re.M)]
        assert [i for i, _, _ in counters] == list(range(workers))
        assert all(c > 0 and d > 0 for _, c, d in counters)
        summary.append(dict(workers=workers, wall=row["wall"],
                            native=float(re.search(r"Resolution time: ([\d.]+) s", raw)[1]),
                            launched=float(re.search(r"c\[([\d.]+)\] All solvers are fully initialized", raw)[1]),
                            conflicts=sum(c for _, c, _ in counters),
                            decisions=sum(d for _, _, d in counters),
                            broadcast_selections=int(re.search(r"sharedCls (\d+)", raw)[1])))

audit = dict(status="PASS", hard_cases=summary, proof_receipt_sha256=sha(proof_receipt),
             result_sha256=sha(HERE / "result.json"))
(HERE / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    print(json.dumps(audit, indent=2))

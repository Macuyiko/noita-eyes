import json
import re
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
driver = runpy.run_path(str(HERE / "run.py"))
sha, read, save = (driver[key] for key in ("sha", "read", "save"))


def check():
    path = HERE / "result.json"
    report = read(path)
    for rel, digest in report["hashes"].items():
        assert sha(ROOT / rel) == digest
    assert [r["label"] for r in report["outcomes"]] == ["control0", "control1", "eyes"]
    preflight = {r["label"]: r for r in report["preflight"]}
    controls = report["outcomes"][:2]
    gate = all(r["status"] == "SATISFIABLE" for r in controls)
    assert gate == (report["outcomes"][2]["status"] != "NOT_RUN_CONTROL_GATE")
    assert all(preflight[r["label"]]["input_support"] > 0 for r in controls)
    cases = []
    for r in report["outcomes"]:
        label, status = r["label"], r["status"]
        assert sha(HERE / f"{label}.cnf") == preflight[label]["cnf_sha256"]
        if status == "NOT_RUN_CONTROL_GATE":
            assert not (HERE / f"{label}.log").exists()
            cases.append(dict(label=label, status=status))
            continue
        log = HERE / f"{label}.log"
        assert sha(log) == r["log_sha256"]
        raw = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8"))
        worker_launch = re.findall(r"c\[([0-9.]+)\] All solvers are fully initialized and launched", raw)
        sharer_launch = re.findall(r"c\[([0-9.]+)\] Sharer 0 will start now", raw)
        counts = re.findall(r"^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", raw, re.M)
        stats = [list(map(int, fields)) for fields in counts]
        assert len({row[0] for row in stats}) == len(stats)
        strategy = re.findall(r"Strategy Basic Stats: receivedCls (\d+), sharedCls (\d+), filteredAtImport: (\d+)", raw)
        if status in {"UNKNOWN", "SATISFIABLE", "UNSATISFIABLE"}:
            assert re.findall(r"^s (\w+)\s*$", raw, re.M) == [status]
            assert not r["state"]["OOMKilled"] and not r["state"]["Running"]
        cases.append(dict(label=label, status=status, seconds=r["seconds"],
                          worker_launch=worker_launch, sharer_launch=sharer_launch,
                          active_workers=sum(c > 0 and d > 0 for _, c, p, t, d in stats),
                          reported_workers=len(stats), conflicts=sum(row[1] for row in stats),
                          decisions=sum(row[4] for row in stats), sharing=strategy))
    audit = dict(status="PASS", result_sha256=sha(path), cases=cases)
    save(HERE / "audit.json", audit)
    print(json.dumps(audit))


if __name__ == "__main__":
    check()

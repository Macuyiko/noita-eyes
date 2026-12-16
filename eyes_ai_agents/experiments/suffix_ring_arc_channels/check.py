import json
import re
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
runner = runpy.run_path(str(HERE / "run.py"))
read, digest = runner["read"], runner["digest"]


def audit():
    path = HERE / "result.json"
    report = read(path)
    for rel, hash_value in report["hashes"].items():
        assert digest((runner["ROOT"] / rel).read_bytes()) == hash_value
    project = runpy.run_path(str(runner["PROJECT"]))
    sources = read(runner["SOURCE"])
    data = [s["rows"] for s in sources] + [read(runner["CORPUS"])["full"]]
    certificates = read(runner["DEPENDENCIES"])["cases"]
    assert len(report["outcomes"]) == len(report["preflight"]) == 3
    assert report["arc_preflight"] == runner["check_arcs"]()
    gate = all("ring" in row for row in report["outcomes"][:2])
    phases = []
    for i, (rows, record, preflight, case) in enumerate(zip(data, report["outcomes"],
            report["preflight"], certificates, strict=True)):
        eqs = case["equations"]
        pairs = [tuple(tuple(rows[p][j-2:j+1]) for p,j in e["cells"]) for e in eqs]
        model, rank, counts = runner["build"](pairs,case["policies"][-1],project)
        assert all(preflight[k] == v for k,v in counts.items())
        assert len(rank) == preflight["active"]
        assert digest(str(model.proto).encode()) == preflight["model_sha256"]
        if i < 2:
            key = sources[i]["ring"]
            assert digest(bytes(key)) == preflight["key_sha256"]
            assert runner["replay"](rows,key,eqs) == preflight["input_support"]
            assert preflight["pinned"] == "OPTIMAL"
        logfile = HERE / (record["label"] + ".log")
        if record["status"] == "NOT_RUN_CONTROL_GATE":
            assert i == 2 and not gate and not logfile.exists()
            phases.append(dict(label=record["label"],status=record["status"]))
            continue
        raw = logfile.read_bytes()
        assert digest(raw) == record["log_sha256"]
        log = raw.decode("ascii")
        assert "num_search_workers: 16" in log and "random_seed: 939" in log
        assert re.findall(r"(?m)^status: (\w+)", log) == [record["status"]]
        assert re.findall(r"(?m)^branches: (\d+)", log) == [str(record["branches"])]
        assert re.findall(r"(?m)^conflicts: (\d+)", log) == [str(record["conflicts"])]
        start = re.findall(r"Starting search at ([0-9.]+)s",log)
        assert len(start) <= 1
        if "ring" in record:
            ring = record["ring"]
            assert digest(bytes(ring)) == record["ring_sha256"]
            assert runner["replay"](rows,ring,eqs) == record["input_support"]
        phases.append(dict(label=record["label"],status=record["status"],wall=record["wall"],
            start=float(start[0]) if start else None,branches=record["branches"],conflicts=record["conflicts"]))
    assert gate == (phases[2]["status"] != "NOT_RUN_CONTROL_GATE")
    result = dict(status="PASS", result_sha256=digest(path.read_bytes()),
                  checker_sha256=digest(Path(__file__).read_bytes()), phases=phases)
    (HERE / "audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(json.dumps(result))


if __name__ == "__main__":
    audit()

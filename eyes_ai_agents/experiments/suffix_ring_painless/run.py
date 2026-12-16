import hashlib
import json
import re
import runpy
import subprocess
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def replay(rows, ties, ring):
    assert sorted(ring) == list(range(83))
    def jump(triple):
        a, b, c = triple
        remaining = [x for x in ring if x != b]
        return (remaining.index(c) - remaining.index(a)) % 82
    # Use the same physical replay of all cells for controls and Eyes.
    inputs = {jump(row[i-2:i+1]) for row in rows.values() for i in range(3, len(row))}
    assert all(jump(e["left"]) == jump(e["right"]) for e in ties)
    return len(inputs)


def invoke(label, cnf):
    name = "eyes-ring-painless-" + label
    args = ["docker", "run", "--name", name, "--cpus=16", "--memory=32g",
            "--mount", f"type=bind,source={HERE},target=/input,readonly", IMAGE,
            "-c=16", "-solver=k", "-shr-strat=1", "-gshr-strat=-1", "-v=1",
            "-t=60", f"/input/{cnf.name}"]
    log = HERE / f"{label}.log"
    start = time.monotonic()
    guard = False
    with log.open("w", encoding="utf-8") as handle:
        process = subprocess.Popen(args, stdout=handle, stderr=subprocess.STDOUT)
        try:
            process.wait(timeout=90)
        except subprocess.TimeoutExpired:
            guard = True
            subprocess.run(["docker", "stop", "--time", "5", name], timeout=20, check=True)
            process.wait(timeout=20)
    elapsed = time.monotonic() - start
    raw = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8"))
    statuses = re.findall(r"^s (SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$", raw, re.M)
    inspected = subprocess.check_output(["docker", "inspect", name, "--format", "{{json .State}}"], text=True, timeout=15)
    state = json.loads(inspected)
    assert not state["Running"]
    assert process.returncode in (0, 10, 20) or guard or state["OOMKilled"]
    assert len(statuses) == 1 or guard or state["OOMKilled"]
    status = "OUTER_GUARD" if guard else "OOM" if state["OOMKilled"] else statuses[0]
    return dict(status=status, seconds=elapsed, log_sha256=sha(log),
                args=args, state=state, exitcode=process.returncode), raw


def recover(raw, clauses, names):
    seen = {}
    for line in raw.splitlines():
        if line.startswith("v "):
            for value in map(int, line[2:].split()):
                if value:
                    assert seen.setdefault(abs(value), value) == value
    values = set(seen.values())
    assert all(any(lit in values for lit in row) for row in clauses)
    assert len(names) == 83 * 7 and set(names.values()) <= seen.keys()
    ranks = [sum(1 << bit for bit in range(7) if names[f"rank_{c}_{bit}"] in values)
             for c in range(83)]
    assert ranks[0] == 0 and sorted(ranks) == list(range(83))
    return sorted(range(83), key=ranks.__getitem__)


def main():
    result_path = HERE / "result.json"
    assert not result_path.exists() and not list(HERE.glob("*.log"))
    prior = HERE.parent / "suffix_ring_policy_subsets/run.py"
    code = runpy.run_path(str(prior))
    corpus = ROOT / "data/corpus.json"
    source = HERE.parent / "suffix_ring_jump/sources.json"
    policy = HERE.parent / "suffix_ring_short_sums/result.json"
    saved_target = HERE.parent / "suffix_ring_all_inside/result.json"
    rows = [s["rows"] for s in read(source)] + [read(corpus)["full"]]
    rings = [s["ring"] for s in read(source)]
    groups = [[e for e in case["equations"] if e["policy"] == k]
              for case in read(policy)["results"] for k in range(3)]
    equations = [sum([group[1:] for group in groups[i:i+3]], []) for i in range(0, 9, 3)]
    assert equations[2] == read(saved_target)["retained"]
    assert all(sum(map(len, r.values())) == 1036 for r in rows)
    image_id = subprocess.check_output(["docker", "image", "inspect", IMAGE, "--format", "{{.Id}}"], text=True, timeout=15)
    assert image_id.strip() == IMAGE
    files = [corpus, source, policy, saved_target, prior, HERE / "PLAN.md", Path(__file__).resolve()]
    report = dict(hashes={p.relative_to(ROOT).as_posix(): sha(p) for p in files},
                  preflight=[], outcomes=[])
    prepared = []
    for i, (label, ties) in enumerate(zip(("control0", "control1", "eyes"), equations)):
        assert [sum(e["policy"] == k for e in ties) for k in range(3)] == [30,31,32]
        raw, metadata = code["encode"](ties, [], 7, orient_h3=False)
        path = HERE / f"{label}.cnf"
        path.write_bytes(raw)
        clauses, names = code["load"](path)
        assert len(names) == 83 * 7 and len(clauses) == metadata["clauses"]
        preflight = dict(label=label, cnf_sha256=sha(path), **metadata)
        if i < 2:
            ring = rings[i]
            rotate = ring.index(0)
            rotated = ring[rotate:] + ring[:rotate]
            ranks = {c: rank for rank, c in enumerate(rotated)}
            assumptions = [names[f"rank_{c}_{b}"] * (1 if ranks[c] >> b & 1 else -1)
                           for c in range(83) for b in range(7)]
            with Solver(name="g4", bootstrap_with=clauses) as solver:
                assert solver.solve(assumptions=assumptions)
                model = set(solver.get_model())
                assert all(any(lit in model for lit in row) for row in clauses)
            preflight.update(input_support=replay(rows[i], ties, rotated),
                             known_key_sha256=hashlib.sha256(bytes(ring)).hexdigest())
        prepared.append((label, path, clauses, names))
        report["preflight"].append(preflight)
    save(result_path, report)
    for i, (label, path, clauses, names) in enumerate(prepared):
        if i == 2 and any(r["status"] != "SATISFIABLE" for r in report["outcomes"]):
            report["outcomes"].append(dict(label=label, status="NOT_RUN_CONTROL_GATE"))
            break
        print("starting", label, flush=True)
        record, raw = invoke(label, path)
        record["label"] = label
        if record["status"] == "SATISFIABLE":
            ring = recover(raw, clauses, names)
            record.update(ring=ring, key_sha256=hashlib.sha256(bytes(ring)).hexdigest(),
                          input_support=replay(rows[i], equations[i], ring))
            if i < 2:
                source_ring = rings[i]
                offset = source_ring.index(0)
                normalized = source_ring[offset:] + source_ring[:offset]
                record["exact_planted_ring_up_to_dihedral"] = ring in [normalized, normalized[:1] + normalized[:0:-1]]
        report["outcomes"].append(record)
        save(result_path, report)
        print(label, record["status"], round(record["seconds"], 3), flush=True)
    save(result_path, report)


if __name__ == "__main__":
    main()

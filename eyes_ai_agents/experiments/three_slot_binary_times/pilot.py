import itertools
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from pysat.solvers import Solver

from encode_bits import encode as bit_formula


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.parent / "three_slot_three_parents"
sys.path.insert(0, str(PREVIOUS))

import run as onehot


IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def controls():
    count = 0
    patterns = sorted({onehot.normalized(i) for i in itertools.product(range(5), repeat=5)})
    for _, chart in onehot.BACKBONES:
        for ct in patterns:
            calls = [onehot.encode(ct, chart, (1, 4, 1), 1), bit_formula(ct, chart, (1, 4, 1), 1)]
            verdict = []
            for _, cnf, _, _ in calls:
                with Solver(name="g4", bootstrap_with=cnf) as sat:
                    verdict.append(sat.solve())
            assert verdict[0] == verdict[1], (chart, ct)
            count += 1
    return count


def run(tag, ct, chart, seconds, known=None):
    top, cnf, kinds, edges = bit_formula(ct, chart, onehot.WINDOW, 38, known)
    formula = HERE / (tag + ".cnf")
    log = HERE / (tag + ".log")
    container = "eyes-painless-binary-times-" + tag
    with formula.open("x", encoding="ascii", newline="\n") as handle:
        handle.write(f"p cnf {top} {len(cnf)}\n")
        handle.writelines(" ".join(map(str, c)) + " 0\n" for c in cnf)
    options = ["docker", "run", "--rm", "--name", container, "--cpus=16", "--memory=24g",
               "--mount", f"type=bind,source={formula},target=/case.cnf,readonly", IMAGE,
               "-c=16", "-solver=k", "-shr-strat=1", "-gshr-strat=-1", "-v=1", f"-t={seconds}", "/case.cnf"]
    start = time.monotonic()
    with log.open("xb") as handle:
        try:
            process = subprocess.run(options, stdout=handle, stderr=subprocess.STDOUT, timeout=seconds + 25)
            code = process.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", container], capture_output=True, timeout=15)
            code = None
    text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8"))
    exact = re.findall(r"^s (\w+)\s*$", text, re.M)
    verdict = exact[0] if len(exact) == 1 else "UNKNOWN_OUTER"
    assert code == {"SATISFIABLE": 10, "UNSATISFIABLE": 20, "UNKNOWN": 0, "UNKNOWN_OUTER": None}[verdict]
    result = {"status": verdict, "seconds": time.monotonic() - start, "variables": top, "clauses": len(cnf),
              "command": options, "files": {p.name: onehot.sha(p) for p in (formula, log)}}
    if verdict == "SATISFIABLE":
        model = {int(v) for line in text.splitlines() if line.startswith("v ")
                 for v in line[2:].split()} - {0}
        assert len(model) == top and {abs(v) for v in model} == set(range(1, top + 1))
        assert all(model.intersection(c) for c in cnf)
        result["witness"] = onehot.recover(ct, chart[:3], kinds, edges, model, onehot.WINDOW)
    print(tag, verdict, round(result["seconds"], 2), top, len(cnf), flush=True)
    return result


if __name__ == "__main__":
    fixed = PREVIOUS / "result.json"
    source = onehot.read(fixed)["cases"]["edge_H"]["source"]
    chart = source["recipe"]
    assert chart[:3] == [0, 1, 0]
    count = controls()
    rows = onehot.read(onehot.CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    refs = (fixed, onehot.CORPUS, PREVIOUS / "encode.py", PREVIOUS / "run.py",
            HERE / "PLAN.md", HERE / "encode_bits.py", HERE / "pilot.py")
    report = {"tiny": count, "hashes": {p.relative_to(ROOT).as_posix(): onehot.sha(p) for p in refs}}
    report["pinned"] = run("pinned", source["body"], chart, 15, source["word"])
    assert "witness" in report["pinned"]
    report["blind"] = run("blind", source["body"], chart[:3], 120)
    if "witness" in report["blind"]:
        report["eyes"] = run("eyes", rows["E2"][3:118], chart[:3], 120)
    (HERE / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

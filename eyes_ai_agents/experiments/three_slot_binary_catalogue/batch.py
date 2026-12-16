import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_binary_times"
sys.path.insert(0, str(PREV))

from pilot import IMAGE, PREVIOUS, bit_formula, onehot


def run(tag, ct, chart, seconds, known=None):
    nv, clauses, kinds, edges = bit_formula(ct, chart, onehot.WINDOW, 38, known)
    formula = HERE / (tag + ".cnf")
    log = HERE / (tag + ".log")
    name = "eyes-catalogue-" + tag.lower().replace("_", "-")
    with formula.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {nv} {len(clauses)}\n")
        out.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
    options = ["docker", "run", "--rm", "--name", name, "--cpus=7", "--memory=12g",
               "--mount", f"type=bind,source={formula},target=/case.cnf,readonly", IMAGE,
               "-c=7", "-solver=k", "-shr-strat=1", "-gshr-strat=-1", "-v=1", f"-t={seconds}", "/case.cnf"]
    start = time.monotonic()
    with log.open("xb") as stream:
        try:
            process = subprocess.run(options, stdout=stream, stderr=subprocess.STDOUT, timeout=seconds + 25)
            code = process.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=15)
            code = None
    text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8"))
    matches = re.findall(r"^s (\w+)\s*$", text, re.M)
    status = matches[0] if len(matches) == 1 else "UNKNOWN_OUTER"
    assert code == {"SATISFIABLE": 10, "UNSATISFIABLE": 20, "UNKNOWN": 0, "UNKNOWN_OUTER": None}[status]
    report = {"status": status, "seconds": time.monotonic() - start, "variables": nv, "clauses": len(clauses),
              "command": options, "files": {p.name: onehot.sha(p) for p in (formula, log)}}
    if status == "SATISFIABLE":
        assignment = {int(v) for s in text.splitlines() if s.startswith("v ") for v in s[2:].split()} - {0}
        assert len(assignment) == nv and {abs(v) for v in assignment} == set(range(1, nv + 1))
        assert all(assignment.intersection(c) for c in clauses)
        report["witness"] = onehot.recover(ct, chart[:3], kinds, edges, assignment, onehot.WINDOW)
    print(tag, status, round(report["seconds"], 2), flush=True)
    return report


def catalogue_arm(args):
    tag, chart, source, actual = args
    assert source["recipe"][:3] == chart
    item = {"chart": chart}
    item["pinned"] = run(tag + "_pinned", source["body"], source["recipe"], 20, source["word"])
    assert "witness" in item["pinned"]
    item["blind"] = run(tag + "_blind", source["body"], chart, 95)
    if "witness" in item["blind"]:
        item["eyes"] = run(tag + "_eyes", actual, chart, 95)
    (HERE / (tag + ".json")).write_text(json.dumps(item, indent=2) + "\n", encoding="utf-8")
    return item


if __name__ == "__main__":
    fixed = PREVIOUS / "result.json"
    sources = onehot.read(fixed)["cases"]
    corpus = onehot.read(onehot.CORPUS)["full"]
    assert sum(map(len, corpus.values())) == 1036
    order = [(t, c, sources[t]["source"], corpus["E2"][3:118])
             for t, c in onehot.BACKBONES if t not in {"star", "edge_H"}]
    assert len(order) == 8
    refs = (fixed, onehot.CORPUS, PREV / "audit.json", PREV / "pilot.py", PREV / "encode_bits.py",
            PREVIOUS / "run.py", HERE / "PLAN.md", Path(__file__))
    receipt = {"hashes": {r.relative_to(ROOT).as_posix(): onehot.sha(r) for r in refs}, "cases": {}}
    with ThreadPoolExecutor(max_workers=3) as workers:
        for (tag, *_), row in zip(order, workers.map(catalogue_arm, order), strict=True):
            receipt["cases"][tag] = row
            (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

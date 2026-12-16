import hashlib
import json
import re
import subprocess
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CASES = HERE.parent / "three_slot_binary_catalogue"
IMAGE = "sha256:d5627a672498c456f2934819694930a30893bc676bc0ef11e63051c953730db9"
CADICAL = "/opt/painless/solvers/cadical/build/cadical"
CHECKER = "/out/lrat-trim"
SOURCE_COMMIT = "b30f400f4ee5c32b77ee566a7c006081b521534f"


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def invoke(tag, entry, arguments, seconds):
    tag = tag.replace("_", "-")
    name = "eyes-direct-lrat-" + tag
    command = ["docker", "run", "--rm", "--name", name, "--cpus=1", "--memory=16g",
               "--mount", f"type=bind,source={CASES},target=/cases,readonly",
               "--mount", f"type=bind,source={HERE},target=/out", "--entrypoint", entry, IMAGE, *arguments]
    log = HERE / (tag + ".log")
    start = time.monotonic()
    with log.open("xb") as stream:
        try:
            process = subprocess.run(command, timeout=seconds, stdout=stream, stderr=subprocess.STDOUT)
            code = process.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=15)
            code = None
    output = log.read_text(encoding="utf-8")
    result = {"command": command, "exit": code, "seconds": time.monotonic() - start,
              "markers": re.findall(r"^s (\w+)\s*$", output, re.M), "log_sha256": sha(log)}
    print(tag, code, result["markers"], round(result["seconds"], 2), flush=True)
    return result, output


def check_model(output, cnf):
    model = {int(x) for row in output.splitlines() if row.startswith("v ")
             for x in row[2:].split()} - {0}
    with cnf.open(encoding="ascii") as stream:
        _, _, variables, clauses = next(stream).split()
        assert len(model) == int(variables) and {abs(x) for x in model} == set(range(1, int(variables) + 1))
        count = 0
        for line in stream:
            c = [int(v) for v in line.split()]
            assert c[-1] == 0 and model.intersection(c[:-1])
            count += 1
        assert count == int(clauses)
    return count


if __name__ == "__main__":
    old = CASES / "result.json"
    target = CASES / "path_TT_eyes.cnf"
    positive = CASES / "path_TT_pinned.cnf"
    data = read(old)["cases"]["path_TT"]
    assert data["eyes"]["status"] == "UNSATISFIABLE"
    assert sha(target) == data["eyes"]["files"][target.name]
    assert sha(positive) == data["pinned"]["files"][positive.name]
    commit = subprocess.check_output(["git", "-C", str(HERE / "upstream"), "rev-parse", "HEAD"], text=True).strip()
    assert commit == SOURCE_COMMIT
    assert sha(HERE / "lrat-trim") == "d2a39f637388c50e5f88449734a71c04613ad513e3f6f5b1c79429bcdaeefa16"
    (HERE / "tiny-unsat.cnf").write_bytes(b"p cnf 1 2\n1 0\n-1 0\n")
    (HERE / "tiny-sat.cnf").write_bytes(b"p cnf 1 2\n1 0\n1 0\n")
    cases = {}
    cases["tiny_solve"], _ = invoke("tiny-solve", CADICAL, ["--lrat", "/out/tiny-unsat.cnf", "/out/tiny.lrat"], 15)
    assert cases["tiny_solve"]["exit"] == 20 and cases["tiny_solve"]["markers"] == ["UNSATISFIABLE"]
    cases["tiny_check"], text = invoke("tiny-check", CHECKER, ["/out/tiny-unsat.cnf", "/out/tiny.lrat"], 15)
    assert cases["tiny_check"]["exit"] == 20 and "s VERIFIED" in text
    cases["tiny_wrong"], text = invoke("tiny-wrong", CHECKER, ["/out/tiny-sat.cnf", "/out/tiny.lrat"], 15)
    assert cases["tiny_wrong"]["exit"] != 20 and "s VERIFIED" not in text
    cases["tiny_sat"], text = invoke("tiny-sat", CADICAL, ["/out/tiny-sat.cnf"], 15)
    assert cases["tiny_sat"]["exit"] == 10 and check_model(text, HERE / "tiny-sat.cnf") == 2
    cases["pinned"], text = invoke("pinned", CADICAL, ["/cases/" + positive.name], 30)
    assert cases["pinned"]["exit"] == 10 and cases["pinned"]["markers"] == ["SATISFIABLE"]
    cases["pinned"]["verified_clauses"] = check_model(text, positive)
    cases["actual"], output = invoke("actual", CADICAL, ["--lrat", "/cases/" + target.name, "/out/path-tt.lrat"], 150)
    status = "UNRESOLVED"
    if cases["actual"]["exit"] == 20 and cases["actual"]["markers"] == ["UNSATISFIABLE"]:
        cases["proof"], text = invoke("proof", CHECKER, ["/cases/" + target.name, "/out/path-tt.lrat"], 140)
        if cases["proof"]["exit"] == 20 and "s VERIFIED" in text:
            status = "VERIFIED_UNSAT"
    elif cases["actual"]["exit"] == 10:
        cases["actual"]["verified_clauses"] = check_model(output, target)
        status = "SAT"
    refs = [old, target, positive, HERE / "lrat-trim", HERE / "PLAN.md", HERE / "run.py", *HERE.glob("*.log"),
            *HERE.glob("*.lrat"), *HERE.glob("*.cnf"), HERE / "upstream/lrat-trim.c"]
    result = {"status": status, "upstream": commit, "cadical_sha256": "8fda45ca59c2700bbfb12452349b5a36955f652715242396cdecc552e369b286",
              "cases": cases, "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs}}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

import hashlib
import json
import re
import subprocess
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
INPUTS = {
    "hard": (ROOT / "experiments/landing_skip_conditioned_rank/caph1_10_1.cnf",
             "04257c7cccd0f594503b5937e028e3800fedfdaaa200cf84650552f314b44047"),
    "plant": (ROOT / "experiments/landing_skip_hidden_modes/capcontrol1_2.cnf",
              "d95d553419ee6e691f9ce0de74b38ad4729d1f6cc00c62980c9226792012c5f9"),
    "corpus": (ROOT / "data/corpus.json",
               "6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276"),
}
SMOKE = ((1, 2), (-1, 2), (1, -2))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(case, path, workers, budget):
    tag = f"{case}-{workers}"
    name = f"eyes-painless-n962-{tag}"
    log = HERE / f"{tag}.log"
    args = ["docker", "run", "--rm", "--name", name, "--cpus=16", "--memory=24g",
            "--mount", f"type=bind,source={path},target=/case.cnf,readonly",
            IMAGE, f"-c={workers}", "-solver=k", "-shr-strat=1", "-gshr-strat=-1",
            "-v=1", f"-t={budget}", "/case.cnf"]
    start = time.monotonic()
    with log.open("xb") as handle:
        try:
            process = subprocess.run(args, stdout=handle, stderr=subprocess.STDOUT,
                                     timeout=budget + 20)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name],
                           capture_output=True, timeout=10)
            raise
    wall = time.monotonic() - start
    report = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8", errors="replace"))
    verdict, = re.findall(r"^s (SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$", report, re.M)
    assert process.returncode in {0, 10, 20}
    if case == "smoke":
        model = {int(value) for row in re.findall(r"^v (.+)$", report, re.M)
                 for value in row.split()} - {0}
        assert not model.intersection(-literal for literal in model)
        assert all(model.intersection(clause) for clause in SMOKE)
    row = dict(case=case, workers=workers, verdict=verdict, wall=wall,
               command=args, exitcode=process.returncode, log_sha256=sha(log))
    print(tag, verdict, round(wall, 3), flush=True)
    return row


def main():
    for path, digest in INPUTS.values():
        assert sha(path) == digest, path
    smoke = HERE / "smoke.cnf"
    with smoke.open("xb") as handle:
        handle.write(b"p cnf 2 3\n1 2 0\n-1 2 0\n1 -2 0\n")
    rows = []
    for workers in (1, 16):
        rows.append(run("smoke", smoke, workers, 10))
        assert rows[-1]["verdict"] == "SATISFIABLE"
        rows.append(run("plant", INPUTS["plant"][0], workers, 10))
        assert rows[-1]["verdict"] == "UNSATISFIABLE"
    for workers in (1, 16):
        rows.append(run("hard", INPUTS["hard"][0], workers, 60))
        assert rows[-1]["verdict"] in {"UNSATISFIABLE", "UNKNOWN"}
    paths = [smoke, HERE / "PLAN.md", Path(__file__), *(item[0] for item in INPUTS.values())]
    with (HERE / "result.json").open("x", encoding="utf-8") as handle:
        json.dump(dict(rows=rows, hashes={p.relative_to(ROOT).as_posix(): sha(p)
                                          for p in paths}), handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()

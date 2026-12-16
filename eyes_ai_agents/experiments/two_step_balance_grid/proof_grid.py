import gzip
import hashlib
import json
import runpy
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROOF_BASE = ROOT / "experiments/two_step_shared_chart/prove.py"
TRIM = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def proof_case(job):
    frame, panels, pair, width = job
    builder = runpy.run_path(str(PROOF_BASE))["build"]
    builder.__globals__["PAIR"] = pair
    builder.__globals__["K"] = width
    cnf, _ = builder(panels)
    with Cadical195(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.conf_budget(160000)
        status = solver.solve_limited()
        proof = solver.get_proof() if status is False else None
    checked = False
    receipt = {}
    if proof:
        name = f"{frame}_{pair[0]}_{pair[1]}"
        with TemporaryDirectory(dir=HERE) as tmp:
            formula_path = Path(tmp) / "input.cnf"
            proof_path = Path(tmp) / "result.drat"
            cnf.to_file(str(formula_path))
            proof_path.write_text("\n".join(proof) + "\n", encoding="ascii")
            validator = subprocess.run([str(TRIM), str(formula_path), str(proof_path)],
                                       capture_output=True, text=True, timeout=60)
            log = validator.stdout + validator.stderr
            checked = "s VERIFIED" in log and "s NOT VERIFIED" not in log
            if checked:
                for path, extension in [(formula_path, "cnf"), (proof_path, "drat")]:
                    artifact = HERE / f"{name}.{extension}.gz"
                    payload = path.read_bytes()
                    compressed = gzip.compress(payload, compresslevel=3, mtime=0)
                    artifact.write_bytes(compressed)
                    receipt[extension] = [artifact.name, digest(payload), digest(compressed)]
                receipt["verifier"] = log
    return {"framing": frame, "pair": pair, "width": width, "status": status,
            "checked": checked, "receipts": receipt}


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    raw = json.loads(corpus)
    input_data = (HERE / "result.json").read_bytes()
    result = json.loads(input_data)
    assert result["corpus_sha256"] == digest(corpus)
    complete = "--all-native" in sys.argv
    output_file = HERE / "proofs.json"
    existing = {}
    if complete and output_file.is_file():
        original = output_file.read_bytes()
        old = json.loads(original)
        assert old["grid_sha256"] == digest(input_data)
        assert old["builder_sha256"] == digest(PROOF_BASE.read_bytes())
        assert old["checker_sha256"] == digest(TRIM.read_bytes())
        (HERE / "pilot_proofs.json").write_bytes(original)
        existing = {(r["framing"], tuple(r["pair"])): r for r in old["records"] if r["checked"]}
    jobs = []
    attempted = 0
    for frame, skip in (("ordinary", 0), ("external", 1)):
        panels = [raw["full"][name][skip:] for name in raw["names"]]
        trials = [*result["frames"][frame]["presolve"], *result["frames"][frame]["active_attempts"]]
        rejected = [(tuple(pair), width) for pair, width, record in trials if record["status"] == "INFEASIBLE"]
        rejected = sorted(set(rejected), key=lambda item: (item[0][1] - item[0][0], item[0]))
        attempted += len(rejected)
        for pair, width in rejected if complete else rejected[:12]:
            if (frame, pair) not in existing:
                jobs.append((frame, panels, pair, width))
    with ProcessPoolExecutor(max_workers=4) as pool:
        records = [*existing.values(), *pool.map(proof_case, jobs)]
    for rec in records:
        print(rec["framing"], rec["pair"], rec["status"], rec["checked"], flush=True)
    output = {"corpus_sha256": digest(corpus), "grid_sha256": digest(input_data),
              "code_sha256": digest(Path(__file__).read_bytes()),
              "builder_sha256": digest(PROOF_BASE.read_bytes()), "checker_sha256": digest(TRIM.read_bytes()),
              "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "native_rejections": attempted, "records": records,
              "pilot_sha256": digest((HERE / "pilot_proofs.json").read_bytes()) if existing else None}
    output_file.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

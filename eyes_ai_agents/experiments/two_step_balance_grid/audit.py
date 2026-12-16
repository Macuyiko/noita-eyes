import gzip
import hashlib
import json
import runpy
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/two_step_shared_chart/result.json"
BUILDER = PRIOR.with_name("prove.py")
TRIM = ROOT / "experiments/ordered_unsat_proof/drat-trim.exe"
Q = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def reflect(pair):
    return Q - pair[1], Q - pair[0]


def replay(panels, pair, width, witness):
    q = witness["chart"]
    assert sorted(q) == list(range(Q))
    steps_at_prefix = {}
    count = 0
    for symbols, ps, steps in zip(panels, witness["selectors"], witness["steps"], strict=True):
        assert len(symbols) == len(ps) == len(steps) + 1
        x = 0
        path = ()
        for i, (symbol, p) in enumerate(zip(symbols, ps, strict=True)):
            assert 0 <= p < width
            assert q[symbol] == (x + p) % Q
            path += (symbol,)
            if i < len(steps):
                step = steps[i]
                assert step in pair and steps_at_prefix.setdefault(path, step) == step
                x = (x + step) % Q
            count += 1
    return count


def verify_case(job):
    record, panels = job
    pair, width, pieces = record["pair"], record["width"], record["receipts"]
    assert record["checked"]
    assert width == min(pair[0], Q - pair[1])
    payloads = {}
    for tag in ("cnf", "drat"):
        filename, digest, archive_digest = pieces[tag]
        compressed = (HERE / filename).read_bytes()
        assert sha(compressed) == archive_digest
        raw = gzip.decompress(compressed)
        assert sha(raw) == digest
        payloads[tag] = raw
    # Regenerate clause order and arguments from the certified pair
    # and live corpus. No result from native presolve is consumed.
    build = runpy.run_path(str(BUILDER))["build"]
    build.__globals__.update(PAIR=pair, K=width)
    formula, _ = build(panels)
    with TemporaryDirectory(dir=HERE) as tmp:
        actual = Path(tmp) / "case.cnf"
        proof = Path(tmp) / "case.drat"
        formula.to_file(str(actual))
        assert actual.read_bytes() == payloads["cnf"]
        proof.write_bytes(payloads["drat"])
        check = subprocess.run([str(TRIM), str(actual), str(proof)], capture_output=True,
                               text=True, timeout=60)
        assert "s VERIFIED" in check.stdout and "s NOT VERIFIED" not in check.stdout
    return [record["framing"], pair]


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(raw)
    before = PRIOR.read_bytes()
    data = (HERE / "result.json").read_bytes()
    proof_data = (HERE / "proofs.json").read_bytes()
    current, proofs, prior = (json.loads(value) for value in (data, proof_data, before))
    assert current["prior_sha256"] == sha(before) and proofs["grid_sha256"] == sha(data)
    assert proofs["corpus_sha256"] == current["corpus_sha256"] == prior["corpus_sha256"] == sha(raw)
    assert current["source_sha256"] == sha((HERE / "run.py").read_bytes())
    assert proofs["code_sha256"] == sha((HERE / "proof_grid.py").read_bytes())
    assert proofs["builder_sha256"] == sha(BUILDER.read_bytes())
    assert proofs["checker_sha256"] == sha(TRIM.read_bytes())
    verified, summary = {}, {}
    for frame, skip in (("ordinary", 0), ("external", 1)):
        panels = [corpus["full"][name][skip:] for name in corpus["names"]]
        native = current["frames"][frame]
        candidate_widths = {tuple(row[1]): row[2] for row in prior["cases"][frame]["outcomes"]
                            if row[3] == "stable" and row[1] != [41, 42]}
        representatives = {min(pair, reflect(pair)) for pair in candidate_widths}
        assert representatives == {tuple(pair) for pair, _, _ in native["presolve"]}
        outcomes = [*native["presolve"], *native["active_attempts"]]
        native_rejected = {tuple(pair) for pair, width, rec in outcomes
                           if rec["status"] == "INFEASIBLE" and width == candidate_widths[tuple(pair)]}
        records = [p for p in proofs["records"] if p["framing"] == frame and p["checked"]]
        assert all(tuple(p["pair"]) in native_rejected for p in records)
        with ProcessPoolExecutor(max_workers=4) as pool:
            verified[frame] = list(pool.map(verify_case, ((p, panels) for p in records)))
        controls = []
        for control in native["controls"]:
            controls.append(replay(control["panels"], control["pair"], control["width"],
                                   control["result"]["witness"]))
        actual = [replay(panels, pair, width, result["witness"]) for pair, width, result in native["active_attempts"]
                  if "witness" in result]
        covered = {tuple(pair) for _, pair in verified[frame]}
        covered |= {reflect(pair) for pair in covered}
        assert covered <= candidate_widths.keys()
        summary[frame] = {"control_cells": controls, "target_cells": actual,
                          "certified_cases": len(covered), "retained": len(candidate_widths) - len(covered)}
        print(frame, summary[frame], flush=True)
    output = {"corpus_sha256": sha(raw), "audit_code_sha256": sha(Path(__file__).read_bytes()),
              "grid_sha256": sha(data), "proof_sha256": sha(proof_data), "summary": summary,
              "verified_proofs": verified, "coordinates": "zero-based, header-inclusive, half-open"}
    (HERE / "audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

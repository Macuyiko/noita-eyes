"""Collect runs.jsonl, calibration.json and audit.json into result.json and print a table."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
meta = json.loads((HERE / "ops.json").read_text())
runs = [json.loads(l) for l in (HERE / "runs.jsonl").read_text().splitlines()]
rows = []
total = {"eyes": 0, "control": 0}
for r in runs:
    s, a = r["stats"], r["args"]
    pairs = s["decks"] if a["mode"] == "A" else s["decks"] * s["clocks"]
    triples = pairs * 3 * s["tn"]
    total[r["target"]] += triples
    rows.append({"tier": r["tier"], "target": r["target"], "framing": "ext" if a["ext"] else "ord", "K": a["K"],
                 "deck_step_pairs": pairs, "actions": s["tn"], "triples": triples, "hits": r["hits"],
                 "best_cells": s["best"], "seconds": s["seconds"], "threads": r["threads"],
                 "seed_range": [a.get("seed_lo"), a.get("seed_hi")] if a["mode"] == "B" else None,
                 "shuffles": a.get("shuf")})
    print(f"{r['tier']:28s} {r['target']:8s} pairs={pairs:.3e} triples={triples:.3e} hits={r['hits']} best={s['best']}")
files = ["PLAN.md", "ops.py", "ops.bin", "lbscan.cpp", "ref.py", "harness.py", "tests.py", "run.py",
         "run_all.ps1", "audit.py", "calibration.json", "runs.jsonl", "audit.json"]
result = {"experiment": "letter_blind_enum", "coordinates": "zero-based, header-inclusive, half-open",
          "corpus_json_sha256": runs[0]["corpus_json_sha256"], "operations": meta["n"], "core_operations": meta["ncore"],
          "triples_total": total, "tiers": rows,
          "sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in files}}
(HERE / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
print(total, hashlib.sha256((HERE / "result.json").read_bytes()).hexdigest())

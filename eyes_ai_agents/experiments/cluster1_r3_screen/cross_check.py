"""Quick fork-only (useOpen=0, useTail=0) diagnostic on 40 sampled Tier 1 & Tier 2 rules
to distinguish pure Cluster-1 fork contradictions from raw-1 opening dependence.
"""
import json
import os
import random
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from calibrate import CORPUS_JSON, HERE, IMAGE, N, format_corpus, parse_results, sha
from run_tier1 import build_tier1_rules
from run_tier2 import build_tier2_catalog


def main():
    full = json.loads(CORPUS_JSON.read_bytes())["full"]
    w1, e2 = full["W1"][1:], full["E2"][1:]
    t1 = build_tier1_rules()
    t2 = build_tier2_catalog()
    rng = random.Random(121303)
    sample = (
        [(f"T1:{r['label']}", r["K"], r["s"], r["B"]) for r in rng.sample(t1, 10)]
        + [(f"2A:{r['label']}", r["K"], r["s"], r["B"]) for r in rng.sample(t2["2A"], 10)]
        + [(f"2B:{r['label']}", r["K"], r["s"], r["B"]) for r in rng.sample(t2["2B"], 10)]
        + [(f"2C:{r['label']}", r["K"], r["s"], r["B"]) for r in rng.sample(t2["2C"], 10)]
    )
    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1scan.cpp").write_bytes((HERE / "c1scan.cpp").read_bytes())

        def run_docker(args):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=300,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "c1scan.cpp", "-o", "c1scan"])
        (td / "corpus").write_text(format_corpus(w1, e2))
        (td / "rules").write_text("".join(f"{i} {K} {s} " + " ".join(map(str, B)) + "\n"
                                          for i, (_, K, s, B) in enumerate(sample)))
        for use_open, use_tail, tag in [(0, 0, "fork_only_no_tail"), (0, 1, "fork_only_with_tail"), (1, 0, "open_no_tail")]:
            out_s = run_docker(["/w/c1scan", "corpus", "rules", "out", 2, use_open, use_tail, 100_000_000, 30.0, 12])
            rows = parse_results((td / "out").read_text())
            print(tag, out_s.strip(), "max_s=", round(max(r["seconds"] for r in rows), 2), flush=True)


if __name__ == "__main__":
    main()

"""Tier 1: Arbitrary-deck (S_83) Cluster-1 (H5 + W1S) screen of all 184 N1067
maximal-window R3 settings + all 4 N1048 triggers across all 82 strides at K=27.

Runs identically on data/corpus.json and on a global random relabeling control.
"""
import hashlib
import json
import os
import random
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

from calibrate import (
    CORPUS_JSON, HERE, IMAGE, N, ROOT, build_n1048_G, dec_panel,
    format_corpus, parse_results, rot, sha,
)

GRID_JSON = ROOT / "experiments/r3_schedule_grid/grid.json"
EYES_JOBS = ROOT / "experiments/r3_local_schedule/eyes.jobs"
FAM_NAMES = {1: "REV_TAIL", 2: "FARO82", 3: "MONGEAN", 4: "INV83"}


def build_tier1_rules() -> list[dict]:
    # Load exact N1067 (family, s, max_w, *G) definitions from eyes.jobs
    job_map = {}
    for line in EYES_JOBS.read_text().splitlines():
        vals = list(map(int, line.split()))
        fam, s, w = vals[0], vals[1], vals[2]
        G = vals[3:]
        assert len(G) == N and sorted(G) == list(range(N))
        job_map[(fam, s, w)] = G

    n1067_jobs = json.loads(GRID_JSON.read_text())["jobs"]
    rules = []
    seen = set()

    # 1. All 184 N1067 maximal-window settings
    for fam, s, w in n1067_jobs:
        G = job_map[(fam, s, w)]
        key = (w, s, tuple(G))
        if key in seen:
            continue
        seen.add(key)
        rules.append(dict(group="N1067_max", label=f"{FAM_NAMES[fam]}_s{s}_K{w}", K=w, s=s, B=G))

    # 2. All 4 triggers x all 82 nonzero strides at K=27 (skip if already covered by K >= 27)
    covered_k27 = {(r["s"], tuple(r["B"])) for r in rules if r["K"] >= 27}
    for name in ("REV_TAIL", "FARO82", "MONGEAN", "INV83"):
        for s in range(1, N):
            G = build_n1048_G(name, s)
            if (s, tuple(G)) in covered_k27:
                continue
            key = (27, s, tuple(G))
            if key in seen:
                continue
            seen.add(key)
            rules.append(dict(group="N1048_all82_K27", label=f"{name}_s{s}_K27", K=27, s=s, B=G))

    return rules


def check_full_corpus(init_deck: list[int], corpus: dict, K: int, s: int, B: list[int]) -> dict:
    out = {}
    for nm, seq in corpus.items():
        ok, hs = dec_panel(init_deck, seq[1:], K, s, B)
        out[nm] = dict(ok=ok, decoded=len(hs), total=len(seq) - 1)
    return out


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1 = full["W1"][1:]
    e2 = full["E2"][1:]
    rho = random.Random(121101).sample(range(N), N)
    w1_ren = [rho[x] for x in w1]
    e2_ren = [rho[x] for x in e2]

    rules = build_tier1_rules()
    print(f"Tier 1 rules: {len(rules)} ({Counter(r['group'] for r in rules)})", flush=True)

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1scan.cpp").write_bytes((HERE / "c1scan.cpp").read_bytes())

        def run_docker(args, timeout=1800):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "c1scan.cpp", "-o", "c1scan"])
        rules_txt = "".join(f"{i} {r['K']} {r['s']} " + " ".join(map(str, r["B"])) + "\n"
                            for i, r in enumerate(rules))
        (td / "rules").write_text(rules_txt)

        res = {
            "hashes": {
                "corpus.json": sha(raw),
                "c1scan.cpp": sha((HERE / "c1scan.cpp").read_bytes()),
                "run_tier1.py": sha(Path(__file__).read_bytes()),
                "grid.json": sha(GRID_JSON.read_bytes()),
                "eyes.jobs": sha(EYES_JOBS.read_bytes()),
                "rules_txt": sha(rules_txt.encode()),
            },
            "n_rules": len(rules),
            "node_cap": 100_000_000,
            "sec_cap": 30.0,
            "datasets": {},
        }

        for dname, ww, ee in [("Eyes", w1, e2), ("rename", w1_ren, e2_ren)]:
            (td / "corpus").write_text(format_corpus(ww, ee))
            t0 = time.monotonic()
            summary = run_docker(["/w/c1scan", "corpus", "rules", "out", 2, 1, 1, 100_000_000, 30.0, 12])
            wall = time.monotonic() - t0
            rows = parse_results((td / "out").read_text())
            assert len(rows) == len(rules)
            by_group = {}
            sats = []
            caps = []
            for r, spec in zip(rows, rules):
                g = spec["group"]
                by_group.setdefault(g, Counter())[r["status"]] += 1
                if r["status"] == 1:
                    # Verify physical replay!
                    okW, hsW = dec_panel(r["init_deck"], ww[:95], spec["K"], spec["s"], spec["B"])
                    okE, hsE = dec_panel(r["init_deck"], ee[:61], spec["K"], spec["s"], spec["B"])
                    assert okW and okE and hsW[:24] == hsE[:24] and hsW[28:56] == hsE[33:61] and hsW[32:65] == hsW[62:95]
                    full_chk = check_full_corpus(r["init_deck"], full, spec["K"], spec["s"], spec["B"]) if dname == "Eyes" else None
                    sats.append(dict(label=spec["label"], group=g, K=spec["K"], s=spec["s"],
                                     mw=r["mw"], me=r["me"], init_deck=r["init_deck"], full_check=full_chk))
                elif r["status"] == 2:
                    caps.append(dict(id=r["id"], label=spec["label"], group=g, K=spec["K"], s=spec["s"],
                                     fork_surv=r["fork_surv"], nodes=r["nodes"], seconds=round(r["seconds"], 2)))
            res["datasets"][dname] = dict(
                wall_seconds=round(wall, 2),
                summary=summary.strip(),
                by_group={g: dict(c) for g, c in by_group.items()},
                sat_count=len(sats),
                cap_count=len(caps),
                sats=sats,
                caps=caps,
                max_rule_sec=round(max(r["seconds"] for r in rows), 3),
                med_rule_sec=round(sorted(r["seconds"] for r in rows)[len(rows) // 2], 4),
                mean_fork_surv=round(sum(r["fork_surv"] for r in rows) / len(rows), 1),
                out_sha=sha((td / "out").read_bytes()),
            )
            print(f"{dname} ({wall:.2f}s): {summary.strip()} | by_group={res['datasets'][dname]['by_group']} "
                  f"| med={res['datasets'][dname]['med_rule_sec']}s max={res['datasets'][dname]['max_rule_sec']}s "
                  f"mean_fork={res['datasets'][dname]['mean_fork_surv']}", flush=True)
            if sats:
                print("  SATS:", [(x["label"], x["full_check"]) for x in sats[:5]], flush=True)
            if caps:
                print("  CAPS (first 10):", [(x["label"], x["fork_surv"], x["nodes"]) for x in caps[:10]], flush=True)

        # Verify global relabeling invariance on deterministic counts
        e_ds, r_ds = res["datasets"]["Eyes"], res["datasets"]["rename"]
        assert e_ds["sat_count"] == r_ds["sat_count"]
        (HERE / "tier1_result.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print("TIER 1 DONE")


if __name__ == "__main__":
    main()

"""Step 1: Calibration + Tier 1 arbitrary-deck (S_83) screen on TRIMMED repeat-supported
Cluster-1 cores (zero overhang, zero forced self-overlap):
  H5_trim:  W1[30:52) ~ E2[35:57) (L=22, R=7)
  W1S_trim: W1[34:60) ~ W1[64:90) (L=26, R=6, gap W1[52:64) = 12 free bits)
"""
import gzip
import hashlib
import json
import os
import random
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/cluster1_r3_screen"))
from calibrate import (
    CORPUS_JSON, IMAGE, N, OPS_BIN, OPS_JSON,
    build_n1048_G, compose, dec_panel, enc_panel, parse_results, rot, sha,
)
from run_tier1 import build_tier1_rules


def fmt_trimmed(w1_body: list[int], e2_body: list[int]) -> str:
    """Format body arrays (0-based, raw 1..102 and 1..117) for trimmed repeat-supported cores."""
    assert len(w1_body) == 102 and len(e2_body) == 117
    assert w1_body[:24] == e2_body[:24]
    parts = [
        [24, *w1_body[0:24]],       # op:   raw [1:25)
        [5,  *w1_body[24:29]],      # privW: raw [25:30) (5 bits)
        [10, *e2_body[24:34]],      # privE: raw [25:35) (10 bits)
        [22, *w1_body[29:51]],      # h5W:   raw [30:52) (22 cells)
        [22, *e2_body[34:56]],      # h5E:   raw [35:57) (22 cells)
        [4],                        # w1sOff: raw 34 = 30 + 4
        [12, *w1_body[51:63]],      # gapW:  raw [52:64) (8 in W1S + 4 free gap)
        [26, *w1_body[63:89]],      # w1sB:  raw [64:90) (26 cells, 0 overlap)
        [13, *w1_body[89:102]],     # tailW: raw [90:103)
        [61, *e2_body[56:117]],     # tailE: raw [57:118)
    ]
    return "\n".join(" ".join(map(str, r)) for r in parts) + "\n"


def make_overhang_breaking_plant(seed: int, K: int, s: int, B: list[int]) -> dict:
    """Plant where H5_trim and W1S_trim hold EXACTLY, while the overhang cells
    (W1[29], W1[52:57), W1[33], W1[60:66)) are deliberately DIFFERENT plaintext!"""
    rng = random.Random(seed)
    deck0 = rng.sample(range(N), N)
    draw = lambda n: [0 if rng.random() < 0.16 else rng.randrange(1, K) for _ in range(n)]
    op = draw(24)
    pw = draw(5)
    pe = draw(10)
    while pw[0] == pe[0]:
        pe[0] = rng.randrange(1, K)
    # Force overhang cell W1[29] (pw[4]) != E2[34] (pe[9])!
    while pw[4] == pe[9]:
        pe[9] = rng.randrange(1, K)
    h5 = draw(22)        # W1[30:52) == E2[35:57)
    w1_52_60 = draw(8)   # in W1S copy 1, DIFFERENT from E2[57:65)!
    w1_60_64 = draw(4)   # free gap before W1[64:90)
    w1s_word = h5[4:22] + w1_52_60  # length 26: W1[34:60) == W1[64:90)
    assert len(w1s_word) == 26
    w1_h = op + pw + h5 + w1_52_60 + w1_60_64 + w1s_word + draw(13)
    e2_57_65 = draw(8)
    while e2_57_65[0] == w1_52_60[0]:
        e2_57_65[0] = rng.randrange(1, K)
    e2_h = op + pe + h5 + e2_57_65 + draw(53)
    assert len(w1_h) == 102 and len(e2_h) == 117
    w1_ct = enc_panel(deck0, w1_h, s, B)
    e2_ct = enc_panel(deck0, e2_h, s, B)
    mw = sum((h == 0) << i for i, h in enumerate(pw))
    me = sum((h == 0) << i for i, h in enumerate(pe))
    return dict(seed=seed, K=K, s=s, deck0=deck0, w1_ct=w1_ct, e2_ct=e2_ct,
                w1_h=w1_h, e2_h=e2_h, mw=mw, me=me)


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1, e2 = full["W1"][1:], full["E2"][1:]
    rho = random.Random(123101).sample(range(N), N)
    w1_ren = [rho[x] for x in w1]
    e2_ren = [rho[x] for x in e2]

    ops_blob = OPS_BIN.read_bytes()
    ops_meta = json.loads(OPS_JSON.read_text())
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]

    plant_specs = [
        ("MONGEAN_s37_K37",  123001, 37, 37, build_n1048_G("MONGEAN", 37)),
        ("FARO82_s37_K37",   123002, 37, 37, build_n1048_G("FARO82", 37)),
        ("INV83_s31_K27",    123003, 27, 31, build_n1048_G("INV83", 31)),
        ("REV_TAIL_s29_K27", 123004, 27, 29, build_n1048_G("REV_TAIL", 29)),
    ]

    # 40 wrong compact rules (20 K=27, 20 K=37)
    rng_w = random.Random(123099)
    dense_ids = [i for i, nm in enumerate(ops_meta["names"][:ops_meta["ncore"]])
                 if nm.split()[0] in ("faro", "faro82", "mongean", "milk", "josephus", "piles", "pow", "exp")]
    wrong_rules = []
    for K, s_lo, s_hi in [(37, 37, 46), (27, 27, 41)]:
        while sum(1 for r in wrong_rules if r[1] == K) < 20:
            s = rng_w.randint(s_lo, s_hi)
            oi = rng_w.choice(dense_ids)
            form = rng_w.randrange(3)
            X = ops[oi]; A = rot(s)
            B = X if form == 0 else (compose(A, X) if form == 1 else compose(X, A))
            if 0 in B[:K] or compose(A, B) == compose(B, A):
                continue
            if any(B == sp[4] and s == sp[3] for sp in plant_specs):
                continue
            wrong_rules.append((f"{ops_meta['names'][oi]}_f{form}_s{s}_K{K}", K, 0, s, B))

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1trim.cpp").write_bytes((HERE / "c1trim.cpp").read_bytes())

        def run_docker(args, timeout=1800):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "-Wall", "c1trim.cpp", "-o", "c1trim"])

        report = {
            "hashes": {
                "corpus.json": sha(raw),
                "c1trim.cpp": sha((HERE / "c1trim.cpp").read_bytes()),
                "PLAN.md": sha((HERE / "PLAN.md").read_bytes()),
                "run_trimmed.py": sha(Path(__file__).read_bytes()),
            },
            "calibration": {"plants": [], "wrong_40": {}},
            "tier1": {},
        }

        # 1. Plant calibration (4 overhang-breaking plants!)
        built = {}
        for label, seed, K, s, B in plant_specs:
            pl = make_overhang_breaking_plant(seed, K, s, B)
            built[label] = pl
            (td / "corpus").write_text(fmt_trimmed(pl["w1_ct"], pl["e2_ct"]))
            (td / "rule").write_text(f"0 {K} 0 {s} " + " ".join(map(str, B)) + "\n")
            run_docker(["/w/c1trim", "corpus", "rule", "out", 1, 1, 100_000_000, 30.0, 1])
            row = parse_results((td / "out").read_text())[0]
            assert row["status"] == 1, (label, row)
            okW, hsW = dec_panel(row["init_deck"], pl["w1_ct"][:89], K, s, B)
            okE, hsE = dec_panel(row["init_deck"], pl["e2_ct"][:56], K, s, B)
            assert okW and okE and hsW[:24] == hsE[:24] and hsW[29:51] == hsE[34:56] and hsW[33:59] == hsW[63:89]
            ef = ([row["mw"], row["me"]] == [pl["mw"], pl["me"]])
            report["calibration"]["plants"].append(dict(
                label=label, exact_fork=ef, true_fork=[pl["mw"], pl["me"]], rec_fork=[row["mw"], row["me"]],
                fork_surv=row["fork_surv"], nodes=row["nodes"], seconds=round(row["seconds"], 4),
            ))
            print(f"TRIM PLANT {label}: SAT exact_fork={ef} fork_surv={row['fork_surv']} "
                  f"nodes={row['nodes']} t={row['seconds']:.3f}s", flush=True)

        # 2. Wrong-rule discrimination on Plant 0 (K=37) and Plant 2 (K=27)
        (td / "wrules").write_text("".join(f"{i} {K} {j} {s} " + " ".join(map(str, B)) + "\n"
                                           for i, (_, K, j, s, B) in enumerate(wrong_rules)))
        for p_label in ("MONGEAN_s37_K37", "INV83_s31_K27"):
            pl = built[p_label]
            (td / "corpus").write_text(fmt_trimmed(pl["w1_ct"], pl["e2_ct"]))
            t0 = time.monotonic()
            out_s = run_docker(["/w/c1trim", "corpus", "wrules", "wout", 1, 1, 100_000_000, 30.0, 12])
            wall = time.monotonic() - t0
            rows = parse_results((td / "wout").read_text())
            by_k = {}
            for r in rows:
                rk = wrong_rules[r["id"]][1]
                by_k.setdefault(rk, []).append(r)
            summ = {str(rk): dict(NO=sum(x["status"] == 0 for x in rl), SAT=sum(x["status"] == 1 for x in rl),
                                  CAP=sum(x["status"] == 2 for x in rl),
                                  med_sec=round(sorted(x["seconds"] for x in rl)[len(rl) // 2], 3),
                                  max_sec=round(max(x["seconds"] for x in rl), 3))
                    for rk, rl in sorted(by_k.items())}
            report["calibration"]["wrong_40"][p_label] = dict(wall=round(wall, 2), by_K=summ)
            print(f"TRIM WRONG 40 on {p_label} ({wall:.2f}s): {out_s.strip()} | {summ}", flush=True)

        # 3. Tier 1 on Eyes + rename (all 421 N1067+N1048 rules, plus j=K-1 for the 4 flagship triggers)
        t1_rules = [dict(label=r["label"], group=r["group"], K=r["K"], trig=0, s=r["s"], B=r["B"])
                    for r in build_tier1_rules()]
        for name in ("REV_TAIL", "FARO82", "MONGEAN", "INV83"):
            for K, s_range in ((27, range(27, 57)), (37, range(37, 47))):
                j = K - 1
                for s in s_range:
                    B = build_n1048_G(name, s)
                    if j in B[:K]: continue
                    t1_rules.append(dict(label=f"{name}_s{s}_K{K}_j{j}", group="N1048_space_last",
                                         K=K, trig=j, s=s, B=B))

        rtxt = "".join(f"{i} {r['K']} {r['trig']} {r['s']} " + " ".join(map(str, r["B"])) + "\n"
                       for i, r in enumerate(t1_rules))
        (td / "t1rules").write_text(rtxt)
        print(f"Running Tier 1 trimmed cores: {len(t1_rules)} rules", flush=True)

        for dname, ww, ee in [("Eyes", w1, e2), ("rename", w1_ren, e2_ren)]:
            (td / "corpus").write_text(fmt_trimmed(ww, ee))
            t0 = time.monotonic()
            out_s = run_docker(["/w/c1trim", "corpus", "t1rules", "t1out", 1, 1, 100_000_000, 30.0, 12])
            wall = time.monotonic() - t0
            out_txt = (td / "t1out").read_text()
            rows = parse_results(out_txt)
            assert len(rows) == len(t1_rules)
            (HERE / f"tier1_{dname}_out.txt.gz").write_bytes(gzip.compress(out_txt.encode("ascii"), mtime=0))
            by_g = {}
            sats = []
            caps = []
            for row, spec in zip(rows, t1_rules):
                by_g.setdefault(spec["group"], Counter())[row["status"]] += 1
                if row["status"] == 1:
                    sats.append(dict(label=spec["label"], K=spec["K"], trig=spec["trig"], s=spec["s"],
                                     mw=row["mw"], me=row["me"], init_deck=row["init_deck"]))
                elif row["status"] == 2:
                    caps.append(dict(label=spec["label"], K=spec["K"], trig=spec["trig"], s=spec["s"],
                                     fork_surv=row["fork_surv"], nodes=row["nodes"], seconds=round(row["seconds"], 2)))
            secs = sorted(r["seconds"] for r in rows)
            report["tier1"][dname] = dict(
                n_rules=len(t1_rules), wall=round(wall, 2), summary=out_s.strip(),
                by_group={g: {str(k): v for k, v in c.items()} for g, c in by_g.items()},
                sat_count=len(sats), cap_count=len(caps), sats=sats[:20], caps=caps[:20],
                med_sec=round(secs[len(secs) // 2], 4), max_sec=round(secs[-1], 3),
                out_sha=sha(out_txt.encode("ascii")),
            )
            print(f"TRIM TIER1 {dname} ({wall:.2f}s): {out_s.strip()} | med={report['tier1'][dname]['med_sec']}s "
                  f"max={report['tier1'][dname]['max_sec']}s | by_g={report['tier1'][dname]['by_group']}", flush=True)

        (HERE / "result.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print("TRIMMED TIER 1 DONE")


if __name__ == "__main__":
    main()

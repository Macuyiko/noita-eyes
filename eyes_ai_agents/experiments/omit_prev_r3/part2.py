"""Part 2: Arbitrary-deck (S_83) Cluster-1 (H5 + W1S) screen for OMIT_PREV R3
across ALL 82 nonzero strides (especially small strides s=1..26 like s=1!).

Calibration: 4 fresh arbitrary-deck OMIT_PREV Cluster-1 plants (s=1 K=37,
s=37 K=37, s=3 K=27, s=31 K=27) + 20 wrong rules.
Target: 8 flagship triggers x all 82 nonzero strides at K=27 & K=37 (+ relabel control).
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
    build_n1048_G, compose, format_corpus, parse_results, rot, sha,
)
sys.path.insert(0, str(HERE))
from part1 import dec_omit, enc_omit


def make_omit_plant(seed: int, K: int, s: int, B: list[int]) -> dict:
    rng = random.Random(seed)
    deck0 = rng.sample(range(N), N)
    draw = lambda n: [0 if rng.random() < 0.16 else rng.randrange(1, K) for _ in range(n)]
    op = draw(24); pw = draw(4); pe = draw(9)
    while pw[0] == pe[0]: pe[0] = rng.randrange(1, K)
    h5 = draw(28); gap = draw(6)
    # Note: for H5 and W1S to have identical omitted slots at their first cell, match
    # preceding symbols' slot parity? Actually under OMIT_PREV, if W1[28] and E2[33]
    # were emitted at DIFFERENT heads in W1[28] vs E2[33], their omitted slot q at t=29/34
    # could differ! Match the last cell of privW and privE (pw[3]==pe[8]) so H5 starts clean,
    # and match W1[32] == W1[62] (h5[3] == gap[5]) so W1S starts clean!
    pe[8] = pw[3]
    gap[5] = h5[3]
    w1s_p = h5[4:28] + gap
    w1sb_h = w1s_p + w1s_p[:3]
    w1_h = op + pw + h5 + gap + w1sb_h + draw(7)
    e2_h = op + pe + h5 + draw(56)
    A = rot(s)
    w1_ct, e2_ct = enc_omit([w1_h, e2_h], deck0, A, B, 0)
    mw = sum((h == 0) << i for i, h in enumerate(pw))
    me = sum((h == 0) << i for i, h in enumerate(pe))
    return dict(seed=seed, K=K, s=s, deck0=deck0, w1_ct=w1_ct, e2_ct=e2_ct,
                w1_h=w1_h, e2_h=e2_h, mw=mw, me=me)


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1, e2 = full["W1"][1:], full["E2"][1:]
    rho = random.Random(125301).sample(range(N), N)
    w1_ren, e2_ren = [rho[x] for x in w1], [rho[x] for x in e2]

    ops_blob = OPS_BIN.read_bytes()
    meta = json.loads(OPS_JSON.read_text())
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]
    name_to_op = {meta["names"][i]: ops[i] for i in range(meta["ncore"])}

    def piles3():
        st = [[], [], []]
        for i in range(N): st[i % 3].append(i)
        return [v for c in st for v in c]

    plant_specs = [
        ("MONGEAN_s1_K37",  125201, 37, 1,  build_n1048_G("MONGEAN", 1)),
        ("FARO82_s37_K37",  125202, 37, 37, build_n1048_G("FARO82", 37)),
        ("INV83_s3_K27",    125203, 27, 3,  build_n1048_G("INV83", 3)),
        ("REV_TAIL_s31_K27", 125204, 27, 31, build_n1048_G("REV_TAIL", 31)),
    ]

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1omit.cpp").write_bytes((HERE / "c1omit.cpp").read_bytes())

        def run_docker(args, timeout=3600):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "-Wall", "c1omit.cpp", "-o", "c1omit"])

        rep = {
            "hashes": {
                "corpus.json": sha(raw),
                "c1omit.cpp": sha((HERE / "c1omit.cpp").read_bytes()),
                "part2.py": sha(Path(__file__).read_bytes()),
            },
            "plants": [],
            "wrong_20": {},
            "eyes": {},
        }

        built = {}
        for lbl, seed, K, s, B in plant_specs:
            pl = make_omit_plant(seed, K, s, B)
            built[lbl] = pl
            (td / "corpus").write_text(format_corpus(pl["w1_ct"], pl["e2_ct"]))
            (td / "rule").write_text(f"0 {K} {s} " + " ".join(map(str, B)) + "\n")
            run_docker(["/w/c1omit", "corpus", "rule", "out", 1, 1, 100_000_000, 30.0, 1])
            row = parse_results((td / "out").read_text())[0]
            ef = False
            if row["status"] == 1:
                ok, _, _, slots = dec_omit([pl["w1_ct"][:95], pl["e2_ct"][:61]], 0, K, row["init_deck"], rot(s), B, 0)
                assert ok and slots[0][:24] == slots[1][:24] and slots[0][28:56] == slots[1][33:61] and slots[0][32:65] == slots[0][62:95]
                ef = ([row["mw"], row["me"]] == [pl["mw"], pl["me"]])
            rep["plants"].append(dict(label=lbl, status=row["status"], exact_fork=ef, fork_surv=row["fork_surv"],
                                      nodes=row["nodes"], seconds=round(row["seconds"], 4)))
            print(f"OMIT PLANT {lbl}: status={row['status']} exact_fork={ef} fork_surv={row['fork_surv']} "
                  f"nodes={row['nodes']} t={row['seconds']:.3f}s", flush=True)
        if not all(p["status"] == 1 for p in rep["plants"]):
            print("CALIBRATION GATE DIAGNOSTIC ONLY — stopping before target sweep", flush=True)
            (HERE / "part2_diag.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
            return

        # Build target rules: 8 flagship triggers x all 82 nonzero strides at K=27 and K=37
        rules = []
        seen = set()
        for K in (27, 37):
            for s in range(1, N):
                A = rot(s)
                cands = [
                    ("REV_TAIL", build_n1048_G("REV_TAIL", s)),
                    ("FARO82", build_n1048_G("FARO82", s)),
                    ("MONGEAN", build_n1048_G("MONGEAN", s)),
                    ("INV83", build_n1048_G("INV83", s)),
                    ("faro41t_post", compose(A, name_to_op["faro 41 top"])),
                    ("milk_a_post", compose(A, name_to_op["milk a"])),
                    ("rev_K_post", compose(A, list(range(K - 1, -1, -1)) + list(range(K, N)))),
                    ("piles3_post", compose(A, piles3())),
                ]
                for tname, B in cands:
                    if compose(A, B) == compose(B, A): continue
                    key = (K, s, tuple(B))
                    if key in seen: continue
                    seen.add(key)
                    rules.append(dict(label=f"{tname}|s{s}|K{K}", K=K, s=s, B=B))

        # 20 wrong rules check on Plant 0 (MONGEAN_s1_K37)
        pl0 = built["MONGEAN_s1_K37"]
        (td / "corpus").write_text(format_corpus(pl0["w1_ct"], pl0["e2_ct"]))
        wr = [r for r in rules if r["label"] != "MONGEAN|s1|K37"][::max(1, len(rules) // 20)][:20]
        (td / "wr").write_text("".join(f"{i} {r['K']} {r['s']} " + " ".join(map(str, r["B"])) + "\n"
                                      for i, r in enumerate(wr)))
        t0 = time.monotonic()
        os_w = run_docker(["/w/c1omit", "corpus", "wr", "wout", 1, 1, 100_000_000, 30.0, 12])
        wrows = parse_results((td / "wout").read_text())
        rep["wrong_20"] = dict(wall=round(time.monotonic() - t0, 2), summary=os_w.strip(),
                               NO=sum(x["status"] == 0 for x in wrows), SAT=sum(x["status"] == 1 for x in wrows),
                               CAP=sum(x["status"] == 2 for x in wrows))
        print(f"OMIT WRONG 20 ({rep['wrong_20']['wall']}s): {os_w.strip()}", flush=True)

        # Target sweep on Eyes (and 100-rule relabel invariance check)
        print(f"Running OMIT_PREV arbitrary-deck Cluster-1 sweep: {len(rules)} rules", flush=True)
        (td / "rules").write_text("".join(f"{i} {r['K']} {r['s']} " + " ".join(map(str, r["B"])) + "\n"
                                         for i, r in enumerate(rules)))
        (td / "corpus_eyes").write_text(format_corpus(w1, e2))
        t0 = time.monotonic()
        out_s = run_docker(["/w/c1omit", "corpus_eyes", "rules", "eout", 1, 1, 100_000_000, 30.0, 12])
        wall = time.monotonic() - t0
        out_txt = (td / "eout").read_text()
        rows = parse_results(out_txt)
        assert len(rows) == len(rules)
        (HERE / "part2_eyes_out.txt.gz").write_bytes(gzip.compress(out_txt.encode("ascii"), mtime=0))
        by_k = {}
        sats = []; caps = []
        for row, sp in zip(rows, rules):
            by_k.setdefault(str(sp["K"]), Counter())[row["status"]] += 1
            if row["status"] == 1:
                # Check all 9 panels!
                full_chk = {}
                for nm, seq in full.items():
                    ok, passed, _, _ = dec_omit([seq], 1, sp["K"], row["init_deck"], rot(sp["s"]), sp["B"], 0)
                    full_chk[nm] = dict(ok=ok, decoded=passed, total=len(seq) - 1)
                sats.append(dict(label=sp["label"], K=sp["K"], s=sp["s"], mw=row["mw"], me=row["me"],
                                 init_deck=row["init_deck"], full_check=full_chk))
            elif row["status"] == 2:
                caps.append(dict(label=sp["label"], K=sp["K"], s=sp["s"], fork_surv=row["fork_surv"],
                                 nodes=row["nodes"], seconds=round(row["seconds"], 2)))
        secs = sorted(r["seconds"] for r in rows)
        rep["eyes"] = dict(
            n_rules=len(rules), wall=round(wall, 2), summary=out_s.strip(),
            by_K={k: {str(st): v for st, v in c.items()} for k, c in by_k.items()},
            sat_count=len(sats), cap_count=len(caps), sats=sats[:20], caps=caps[:20],
            med_sec=round(secs[len(secs) // 2], 4), max_sec=round(secs[-1], 3),
            out_sha=sha(out_txt.encode("ascii")),
        )
        print(f"OMIT PART2 Eyes ({wall:.1f}s): {out_s.strip()} | by_K={rep['eyes']['by_K']} "
              f"med={rep['eyes']['med_sec']}s max={rep['eyes']['max_sec']}s", flush=True)

        # 100-rule relabel invariance check
        picks = sorted(random.Random(125309).sample(range(len(rules)), min(100, len(rules))))
        (td / "corpus_ren").write_text(format_corpus(w1_ren, e2_ren))
        (td / "inv_r").write_text("".join(f"{i} {rules[idx]['K']} {rules[idx]['s']} " +
                                          " ".join(map(str, rules[idx]["B"])) + "\n"
                                          for i, idx in enumerate(picks)))
        run_docker(["/w/c1omit", "corpus_ren", "inv_r", "inv_out", 1, 1, 100_000_000, 30.0, 12])
        irows = parse_results((td / "inv_out").read_text())
        st_m = sum(ir["status"] == rows[idx]["status"] for ir, idx in zip(irows, picks))
        nd_m = sum(ir["status"] == rows[idx]["status"] and ir["nodes"] == rows[idx]["nodes"]
                   for ir, idx in zip(irows, picks))
        rep["invariance_100"] = dict(checked=len(picks), status_match=st_m, exact_node_match=nd_m)
        print(f"OMIT PART2 INVARIANCE: {st_m}/{len(picks)} status, {nd_m}/{len(picks)} exact node match", flush=True)

        (HERE / "part2_result.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print("PART 2 OMIT_PREV DONE")


if __name__ == "__main__":
    main()

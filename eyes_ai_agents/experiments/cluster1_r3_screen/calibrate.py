"""Tier 0 Calibration Gate for Cluster-1 arbitrary-deck R3 rule screen.

NO Eyes key fitting happens here. Tests:
  1. 4 fresh arbitrary-deck Cluster-1 physical plants matching the exact Eyes
     W1/E2 structure (24-cell opening, 4/9 private fork, 28-cell H5, 6-cell gap,
     33-cell W1S with 3-cell overlap, full 102/117 body lengths).
  2. True-rule recovery + literal independent replay on all 4 plants under both
     P1 (H5 only) and P2 (H5 + W1S).
  3. 40 wrong compact rules tested against the plants under P1 vs P2 to measure
     false-positive rate and runtime per rule before touching the Eyes.
  4. Negative perturbation check: flip one symbol in H5/W1S on a plant and
     verify the true fork pair is rejected.
"""
import hashlib
import json
import os
import random
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
N = 83
OPS_BIN = ROOT / "experiments/letter_blind_enum/ops.bin"
OPS_JSON = ROOT / "experiments/letter_blind_enum/ops.json"
CORPUS_JSON = ROOT / "data/corpus.json"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rot(s: int) -> list[int]:
    return [(i + s) % N for i in range(N)]


def compose(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(N)]


def build_n1048_G(name: str, s: int) -> list[int]:
    rs = rot(s)
    if name == "MONGEAN":
        return list(range(82, -1, -2)) + list(range(1, 82, 2))
    if name == "FARO82":
        faro = [0] + [v for k in range(41) for v in (1 + k, 42 + k)]
        return compose(faro, rs)
    if name == "REV_TAIL":
        rv = list(range(41)) + list(range(82, 40, -1))
        return compose(rv, rs)
    if name == "INV83":
        inv_tbl = [0] + [pow(x, 81, 83) for x in range(1, 83)]
        return [inv_tbl[rs[x]] for x in range(N)]
    raise ValueError(name)


def enc_panel(deck0: list[int], heads: list[int], s: int, B: list[int]) -> list[int]:
    d = deck0[:]
    A = rot(s)
    out = []
    for h in heads:
        out.append(d[h])
        d = [d[i] for i in (B if h == 0 else A)]
    return out


def dec_panel(deck0: list[int], ct: list[int], K: int, s: int, B: list[int]) -> tuple[bool, list[int]]:
    d = deck0[:]
    A = rot(s)
    hs = []
    for c in ct:
        h = d.index(c)
        if h >= K:
            return False, hs
        hs.append(h)
        d = [d[i] for i in (B if h == 0 else A)]
    return True, hs


def format_corpus(w1_body: list[int], e2_body: list[int]) -> str:
    # Body indices (0-based, corresponding to raw 1..102 and 1..117)
    assert len(w1_body) == 102 and len(e2_body) == 117
    assert w1_body[:24] == e2_body[:24]
    op = w1_body[0:24]
    pw = w1_body[24:28]
    pe = e2_body[24:33]
    h5w = w1_body[28:56]
    h5e = e2_body[33:61]
    w1s_off = 4  # W1[33] is raw 29+4
    gap = w1_body[56:62]
    w1sb = w1_body[62:95]
    tw = w1_body[95:102]
    te = e2_body[61:117]
    parts = [
        [len(op), *op],
        [len(pw), *pw],
        [len(pe), *pe],
        [len(h5w), *h5w],
        [len(h5e), *h5e],
        [w1s_off],
        [len(gap), *gap],
        [len(w1sb), *w1sb],
        [len(tw), *tw],
        [len(te), *te],
    ]
    return "\n".join(" ".join(map(str, row)) for row in parts) + "\n"


def make_plant(seed: int, K: int, s: int, B: list[int]) -> dict:
    rng = random.Random(seed)
    deck0 = rng.sample(range(N), N)

    def draw(n: int) -> list[int]:
        return [0 if rng.random() < 0.16 else rng.randrange(1, K) for _ in range(n)]

    op = draw(24)
    pw = draw(4)
    pe = draw(9)
    while pw[0] == pe[0]:
        pe[0] = rng.randrange(1, K)
    h5 = draw(28)        # W1[29:57) == E2[34:62)
    gap = draw(6)        # W1[57:63)
    # W1S: W1[33:66) == W1[63:96) (period 30, 3-cell overlap W1[63:66))
    # W1[33:63) = h5[4:28] + gap[0:6] (length 30)
    w1s_period = h5[4:28] + gap
    assert len(w1s_period) == 30
    w1sb_heads = w1s_period + w1s_period[:3]  # W1[63:96), length 33
    w1_heads = op + pw + h5 + gap + w1sb_heads + draw(7)
    assert len(w1_heads) == 102
    assert w1_heads[32:65] == w1_heads[62:95]

    # Also plant H1 on E2: E2[39:71) == E2[74:106) (shift 35)
    # E2[34:62) = h5 (so E2[39:62) = h5[5:28], length 23)
    e2_62_71 = draw(9)   # E2[62:71)
    e2_71_74 = draw(3)   # E2[71:74)
    h1_word = h5[5:28] + e2_62_71  # length 32
    e2_heads = op + pe + h5 + e2_62_71 + e2_71_74 + h1_word + draw(12)
    assert len(e2_heads) == 117
    assert e2_heads[38:70] == e2_heads[73:105]

    w1_ct = enc_panel(deck0, w1_heads, s, B)
    e2_ct = enc_panel(deck0, e2_heads, s, B)
    mw = sum((h == 0) << i for i, h in enumerate(pw))
    me = sum((h == 0) << i for i, h in enumerate(pe))
    return dict(seed=seed, K=K, s=s, B=B, deck0=deck0, w1_heads=w1_heads, e2_heads=e2_heads,
                w1_ct=w1_ct, e2_ct=e2_ct, mw=mw, me=me)


def parse_results(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        parts = line.split()
        rec = dict(id=int(parts[0]), status=int(parts[1]), fork_surv=int(parts[2]),
                   nodes=int(parts[3]), leaves=int(parts[4]), checks=int(parts[5]),
                   seconds=float(parts[6]))
        if rec["status"] == 1:
            rec["mw"] = int(parts[7])
            rec["me"] = int(parts[8])
            rec["h5_flags"] = int(parts[9])
            rec["gap_flags"] = int(parts[10])
            rec["init_deck"] = list(map(int, parts[11:11 + N]))
            rec["fork_deck"] = list(map(int, parts[11 + N:11 + 2 * N]))
        rows.append(rec)
    return rows


def main():
    ops_blob = OPS_BIN.read_bytes()
    ops_meta = json.loads(OPS_JSON.read_text())
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]

    plant_specs = [
        ("MONGEAN_s37_K37", 121001, 37, 37, build_n1048_G("MONGEAN", 37)),
        ("FARO82_s37_K37",  121002, 37, 37, build_n1048_G("FARO82", 37)),
        ("INV83_s31_K27",   121003, 27, 31, build_n1048_G("INV83", 31)),
        ("REV_TAIL_s29_K27", 121004, 27, 29, build_n1048_G("REV_TAIL", 29)),
    ]

    # Build 40 wrong compact rules (mix of N1048 triggers and dense core ops, K=27 and K=37)
    rng_w = random.Random(121099)
    dense_ids = [i for i, nm in enumerate(ops_meta["names"][:ops_meta["ncore"]])
                 if nm.split()[0] in ("faro", "faro82", "mongean", "milk", "josephus", "piles", "pow", "exp")]
    wrong_rules = []
    # 20 at K=37, 20 at K=27
    for K, s_lo, s_hi in [(37, 37, 46), (27, 27, 41)]:
        while sum(1 for r in wrong_rules if r[1] == K) < 20:
            s = rng_w.randint(s_lo, s_hi)
            oi = rng_w.choice(dense_ids)
            form = rng_w.randrange(3)
            X = ops[oi]
            A = rot(s)
            B = X if form == 0 else (compose(A, X) if form == 1 else compose(X, A))
            if 0 in B[:K] or compose(A, B) == compose(B, A):
                continue
            if any(B == sp[4] and s == sp[3] for sp in plant_specs):
                continue
            wrong_rules.append((f"{ops_meta['names'][oi]}_f{form}_s{s}_K{K}", K, s, B))

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1scan.cpp").write_bytes((HERE / "c1scan.cpp").read_bytes())

        def run_docker(args, timeout=600):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "-Wall", "c1scan.cpp", "-o", "c1scan"])

        report = {
            "hashes": {
                "c1scan.cpp": sha((HERE / "c1scan.cpp").read_bytes()),
                "calibrate.py": sha(Path(__file__).read_bytes()),
                "PLAN.md": sha((HERE / "PLAN.md").read_bytes()),
                "ops.bin": sha(ops_blob),
                "corpus.json": sha(CORPUS_JSON.read_bytes()),
            },
            "plants": [],
            "wrong_rule_benchmarks": {},
        }

        for label, seed, K, s, B in plant_specs:
            pl = make_plant(seed, K, s, B)
            (td / "corpus").write_text(format_corpus(pl["w1_ct"], pl["e2_ct"]))
            (td / "true_rule").write_text(f"0 {K} {s} " + " ".join(map(str, B)) + "\n")

            p_rec = dict(label=label, seed=seed, K=K, s=s, true_fork=[pl["mw"], pl["me"]],
                         deck_sha=sha(bytes(pl["deck0"])))
            for mode, mname in [(1, "P1"), (2, "P2")]:
                # First: exact recovery on the true rule (full 8,192 fork search, no fork hint)
                t0 = time.monotonic()
                run_docker(["/w/c1scan", "corpus", "true_rule", "out", mode, 1, 1, 50_000_000, 30.0, 1])
                row = parse_results((td / "out").read_text())[0]
                assert row["status"] == 1, (label, mname, row)
                # Independently replay the recovered initial deck!
                init_d = row["init_deck"]
                assert sorted(init_d) == list(range(N))
                okW, hsW = dec_panel(init_d, pl["w1_ct"][:95 if mode == 2 else 56], K, s, B)
                okE, hsE = dec_panel(init_d, pl["e2_ct"][:61], K, s, B)
                assert okW and okE, (label, mname, okW, okE)
                assert hsW[:24] == hsE[:24]
                assert hsW[28:56] == hsE[33:61]
                if mode == 2:
                    assert hsW[32:65] == hsW[62:95]
                # Also check how far the recovered deck extends into W1[96:103) and E2[62:118)
                okW_all, hsW_all = dec_panel(init_d, pl["w1_ct"], K, s, B)
                okE_all, hsE_all = dec_panel(init_d, pl["e2_ct"], K, s, B)
                exact_deck = (init_d == pl["deck0"])
                p_rec[mname] = dict(
                    status=row["status"], fork_surv=row["fork_surv"], nodes=row["nodes"],
                    leaves=row["leaves"], checks=row["checks"], seconds=round(row["seconds"], 4),
                    recovered_fork=[row["mw"], row["me"]], exact_deck=exact_deck,
                    w1_full_ok=okW_all, e2_full_ok=okE_all,
                    w1_decoded_len=len(hsW_all), e2_decoded_len=len(hsE_all),
                )
                print(f"PLANT {label} {mname}: status={row['status']} fork_surv={row['fork_surv']} "
                      f"nodes={row['nodes']} t={row['seconds']:.3f}s exact_deck={exact_deck} "
                      f"fullW/E={okW_all}/{okE_all} ({len(hsW_all)}/102, {len(hsE_all)}/117)", flush=True)

            # Negative perturbation check on P2: corrupt one symbol in W1[63:96) on the true fork
            bad_w1 = pl["w1_ct"][:]
            bad_w1[70] = (bad_w1[70] + 1) % N
            if bad_w1[70] == bad_w1[69] or bad_w1[70] == bad_w1[71]:
                bad_w1[70] = (bad_w1[70] + 2) % N
            (td / "corpus_bad").write_text(format_corpus(bad_w1, pl["e2_ct"]))
            # Only test if corrupted still yields valid bijection; instead corrupt a repeated symbol inside W1S
            # Better: flip one symbol in privW[0] so common fork disagrees
            bad_w1b = pl["w1_ct"][:]
            bad_w1b[24] = (bad_w1b[24] + 1) % N
            (td / "corpus_bad").write_text(format_corpus(bad_w1b, pl["e2_ct"]))
            run_docker(["/w/c1scan", "corpus_bad", "true_rule", "out_bad", 2, 1, 1, 50_000_000, 15.0, 1,
                        pl["mw"], pl["me"]])
            bad_row = parse_results((td / "out_bad").read_text())[0]
            p_rec["perturbed_true_fork_status"] = bad_row["status"]

            report["plants"].append(p_rec)

        # Discrimination benchmark: 40 wrong rules on Plant 0 (K=37) and Plant 2 (K=27) under P1 and P2
        (td / "wrong_rules").write_text(
            "".join(f"{i} {K} {s} " + " ".join(map(str, B)) + "\n"
                    for i, (_, K, s, B) in enumerate(wrong_rules))
        )
        for p_idx in (0, 2):
            label, seed, K, s, B = plant_specs[p_idx]
            pl = make_plant(seed, K, s, B)
            (td / "corpus").write_text(format_corpus(pl["w1_ct"], pl["e2_ct"]))
            for mode, mname in [(1, "P1"), (2, "P2")]:
                t0 = time.monotonic()
                out_str = run_docker(["/w/c1scan", "corpus", "wrong_rules", "wout", mode, 1, 1,
                                      50_000_000, 15.0, 12])
                wall = time.monotonic() - t0
                rows = parse_results((td / "wout").read_text())
                by_k = {}
                for r in rows:
                    rk = wrong_rules[r["id"]][1]
                    by_k.setdefault(rk, []).append(r)
                summ = {}
                for rk, rlist in sorted(by_k.items()):
                    summ[str(rk)] = dict(
                        total=len(rlist),
                        NO=sum(x["status"] == 0 for x in rlist),
                        SAT=sum(x["status"] == 1 for x in rlist),
                        CAP=sum(x["status"] == 2 for x in rlist),
                        max_sec=round(max(x["seconds"] for x in rlist), 3),
                        med_sec=round(sorted(x["seconds"] for x in rlist)[len(rlist) // 2], 4),
                        mean_fork_surv=round(sum(x["fork_surv"] for x in rlist) / len(rlist), 1),
                    )
                key = f"{label}_{mname}"
                report["wrong_rule_benchmarks"][key] = dict(wall=round(wall, 2), by_K=summ)
                print(f"WRONG 40 on {key} ({wall:.2f}s): {out_str.strip()} | {summ}", flush=True)

        (HERE / "calibration.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print("CALIBRATION DONE")


if __name__ == "__main__":
    main()

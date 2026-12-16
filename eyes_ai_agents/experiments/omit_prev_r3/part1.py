"""Part 1: Exact OMIT_PREV R3 screen on structured & seeded decks (ZERO alignment assumptions, up to K=64).

Phase 1 (Calibration Gate):
  - Truncated-Eyes exact equivalence against independent literal Python enumeration
    across 4 configurations (ord/ext x K=37/K=64).
  - 8 full-size planted OMIT_PREV keys (affine, named, PM, MSVC; K=27,37,63; s=1 and s=37;
    ord & ext), verifying recovery and 7-panel -> 2-panel held-out prediction.
Phase 2 (Target + global relabeling control):
  - Affine decks x all 83 strides x all 30,298 actions x 3 forms (K=64, ord & ext).
  - Named core decks (1,493 ops+invs x 83 cuts) x 83 strides x 1,493 core actions (K=64, ord & ext).
  - Seeded PM/MSVC/ANSI/MT decks x 83 strides x 1,493 core actions (K=64 ord, K=42 ord & ext).
"""
import hashlib
import json
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/letter_blind_enum"))
import ref

IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
N = 83
OPS_BIN = ROOT / "experiments/letter_blind_enum/ops.bin"
OPS_JSON = ROOT / "experiments/letter_blind_enum/ops.json"
CORPUS_JSON = ROOT / "data/corpus.json"
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def enc_omit(plain_rows, deck0, A, B, j):
    out = []
    for row in plain_rows:
        d = list(deck0); prev = -1; ct = []
        for p in row:
            q = d.index(prev) if prev >= 0 else N
            sl = p if p < q else p + 1
            c = d[sl]; assert c != prev
            ct.append(c); prev = c
            d = [d[i] for i in (B if p == j else A)]
        out.append(ct)
    return out


def dec_omit(rows, ext, K, deck0, A, B, j):
    passed = trigs = 0; slots = []
    for row in rows:
        d = list(deck0); prev = -1; line = []
        for c in row[ext:]:
            sl = d.index(c)
            q = d.index(prev) if prev >= 0 else N
            if sl == q: return False, passed, trigs, slots
            p = sl if sl < q else sl - 1
            if p >= K: return False, passed, trigs, slots
            passed += 1; line.append(p); prev = c
            if j is not None and p == j:
                trigs += 1; d = [d[i] for i in B]
            else:
                d = [d[i] for i in A]
        slots.append(line)
    return True, passed, trigs, slots


def parse_hits(path: Path):
    hits, stats, best = [], {}, None
    for line in path.read_text().splitlines():
        if line.startswith("HIT "):
            deck, clock, key, pos0, tail = [part.split() for part in line[4:].split("|")]
            hits.append((tuple(map(int, deck)), int(clock[0]), *map(int, key),
                         *map(int, tail), tuple(map(int, pos0))))
        elif line.startswith("STATS "):
            stats = {k: float(v) if "." in v else int(v) for k, v in (x.split("=") for x in line[6:].split())}
        elif line.startswith("BEST "):
            best = line[5:]
    return hits, stats, best


def deck_from_pos0(pos0):
    d = [0] * N
    for sym, sl in enumerate(pos0): d[sl] = sym
    return d


def write_corpus(rows, path: Path):
    path.write_text("".join(" ".join(map(str, [len(r), *r])) + "\n" for r in rows), encoding="ascii")


def main():
    raw_c = CORPUS_JSON.read_bytes()
    full = json.loads(raw_c)["full"]
    names = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
    real_rows = [list(full[nm]) for nm in names]
    assert sum(map(len, real_rows)) == 1036
    perm_ctrl = random.Random(125001).sample(range(N), N)
    ctrl_rows = [[perm_ctrl[v] for v in r] for r in real_rows]

    ops_blob = OPS_BIN.read_bytes()
    meta = json.loads(OPS_JSON.read_text())
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]
    ncore, nall = meta["ncore"], meta["n"]

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "lbscan_omit.cpp").write_bytes((HERE / "lbscan_omit.cpp").read_bytes())
        (td / "ops.bin").write_bytes(ops_blob)

        def run_docker(args, timeout=3600):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-march=native", "-fopenmp", "lbscan_omit.cpp", "-o", "lbscan_omit"])

        def engine(timeout=3600, **kw):
            return run_docker(["/w/lbscan_omit", *(f"{k}={v}" for k, v in kw.items())], timeout=timeout)

        # --- Phase 1A: Truncated-Eyes exact brute-force cross-check ---
        rng = random.Random(125100)
        sub_ops = [ops[i] for i in rng.sample(range(nall), 40)]
        (td / "t_ops.bin").write_bytes(bytes(v for g in sub_ops for v in g))
        xcheck = []
        for ext, K, cut in [(0, 37, 4), (1, 37, 5), (0, 64, 3), (1, 64, 4)]:
            trows = [r[:cut + 1] for r in real_rows]
            write_corpus(trows, td / "t_corp.txt")
            decks = [rng.sample(range(N), N) for _ in range(30)]
            for deck in decks:
                want = sorted({r[t] for r in trows for t in range(ext, min(len(r), 2))})
                for sl, sym in zip(rng.sample(range(K), len(want)), want):
                    at = deck.index(sym); deck[at], deck[sl] = deck[sl], deck[at]
            (td / "t_decks.bin").write_bytes(bytes(v for d in decks for v in d))
            s_ids = [1, 37, 41]
            engine(mode="A", corpus="t_corp.txt", ops="t_ops.bin", decks="t_decks.bin",
                   clocks="rot", clock_list=",".join(map(str, s_ids)), ext=ext, K=K, out="t_hits.txt", threads=4)
            hits, _, _ = parse_hits(td / "t_hits.txt")
            fast = {(h[0][1], h[1], h[2], h[3], h[4]) for h in hits}
            assert len(fast) == len(hits)
            slow = set()
            for di, dk in enumerate(decks):
                for s in s_ids:
                    A = ref.rot(s)
                    ok, _, _, _ = dec_omit(trows, ext, K, dk, A, A, None)
                    if ok: slow.add((di, s, -1, -1, -1))
                    for var in range(3):
                        for xi, X in enumerate(sub_ops):
                            B = ref.trigger_perm(A, X, var)
                            for j in range(K):
                                ok, _, tr, _ = dec_omit(trows, ext, K, dk, A, B, j)
                                if ok and tr: slow.add((di, s, var, xi, j))
            assert fast == slow, (ext, K, len(fast), len(slow), sorted(fast ^ slow)[:5])
            xcheck.append(dict(ext=ext, K=K, cut=cut, survivors=len(fast)))
            print(f"XCHECK ext={ext} K={K}: exact match ({len(fast)} survivors)", flush=True)

        # --- Phase 1B: 8 full-size planted OMIT_PREV keys (incl s=1 and K=63!) ---
        plants_rep = []
        plant_cases = [
            ("affine_s1_K37_ord",  "affine", 0, 37, 1,  64, nall),
            ("affine_s37_K63_ext", "affine", 1, 63, 37, 64, nall),
            ("named_s1_K63_ord",   "opsdecks", 0, 63, 1, 64, ncore),
            ("named_s37_K37_ext",  "opsdecks", 1, 37, 37, 64, ncore),
            ("pm_s1_K63_ord",      "pm", 0, 63, 1, 64, ncore),
            ("pm_s37_K37_ext",     "pm", 1, 37, 37, 42, ncore),
            ("msvc_s1_K37_ord",    "msvc", 0, 37, 1, 64, ncore),
            ("msvc_s37_K27_ext",   "msvc", 1, 27, 37, 42, ncore),
        ]
        for label, src, ext, k_true, s_true, K_bound, tn in plant_cases:
            j = rng.randrange(k_true)
            var = rng.randrange(3)
            xi = rng.randrange(tn)
            A = ref.rot(s_true)
            B = ref.trigger_perm(A, ops[xi], var)
            kw = dict(mode="A", clocks="rot", ext=ext, K=K_bound, tn=tn, corpus="p_c.txt", out="p_h.txt", threads=12)
            if src == "affine":
                am, bm = rng.randrange(1, N), rng.randrange(N)
                deck = [(am * i + bm) % N for i in range(N)]
                want_d = (0, am, bm, 0)
                kw.update(decks="affine", clock_list=f"{s_true},2,37")
            elif src == "opsdecks":
                dense = [i for i in range(ncore) if sum(ops[i][t] == t for t in range(N)) < 8
                         and not meta["names"][i].startswith("aff")]
                op_i, inv_f, cut_k = rng.choice(dense), rng.randrange(2), rng.randrange(N)
                base = ops[op_i]
                if inv_f: base = [base.index(i) for i in range(N)]
                deck = [base[(i + cut_k) % N] for i in range(N)]
                want_d = (1, op_i, inv_f, cut_k)
                kw.update(decks="opsdecks", ndops=ncore, clock_list=f"{s_true},5")
            else:
                code = "df" if src == "pm" else "im"
                o = rng.randrange(4)
                seed = rng.randrange(1, 100000)
                deck = ref.oriented(ref.sigma(src, seed, code), o)
                want_d = (10 + (0 if src == "pm" else 1), seed, 0, o)
                lo = max(1, seed - rng.randrange(5000))
                kw.update(mode="B", gen=src, shuf=code, seed_lo=lo, seed_hi=lo + 10000, clock_list=f"{s_true},19")

            # Generate realistic prose-like slot sequences
            plain = []
            for n in LENGTHS:
                row = []
                while len(row) < n:
                    row += [rng.choice([p for p in range(k_true) if p != j]) for _ in range(rng.randint(1, 8))]
                    row.append(j)
                plain.append(row[:n])
            cipher = enc_omit([r[ext:] for r in plain], deck, A, B, j)
            if ext: cipher = [[rng.randrange(N)] + c for c in cipher]
            write_corpus(cipher[:7], td / "p_c.txt")
            engine(**kw)
            hits, stats, _ = parse_hits(td / "p_h.txt")
            want = (want_d, s_true, var, xi, j)
            got = [(h[0], h[1], h[2], h[3], h[4]) for h in hits]
            assert want in got, (label, want, got[:3])
            # Verify held-out 2 panels (W4, E5)
            d_rec = deck_from_pos0(hits[got.index(want)][7])
            ok_ho, passed_ho, _, slots_ho = dec_omit(cipher[7:], ext, K_bound, d_rec, A, B, j)
            assert ok_ho and slots_ho == [r[ext:] for r in plain[7:]]
            plants_rep.append(dict(label=label, hits_7panel=len(hits), heldout_cells=passed_ho,
                                   seconds=stats["seconds"]))
            print(f"PLANT {label}: recovered (hits={len(hits)}, heldout={passed_ho}, {stats['seconds']}s)", flush=True)

        # --- Phase 2: Target tiers on Eyes + relabeling control ---
        write_corpus(real_rows, td / "eyes.txt")
        write_corpus(ctrl_rows, td / "ctrl.txt")

        tiers = [
            ("affine_K64_ord", dict(mode="A", decks="affine", clocks="rot", tn=nall, K=64, ext=0)),
            ("affine_K64_ext", dict(mode="A", decks="affine", clocks="rot", tn=nall, K=64, ext=1)),
            ("named_core_K64_ord", dict(mode="A", decks="opsdecks", ndops=ncore, clocks="rot", tn=ncore, K=64, ext=0)),
            ("named_core_K64_ext", dict(mode="A", decks="opsdecks", ndops=ncore, clocks="rot", tn=ncore, K=64, ext=1)),
            ("pm_2p18_K64_ord",   dict(mode="B", gen="pm",   shuf="df,if,uf,dr", seed_lo=1, seed_hi=1 << 18, tn=ncore, K=64, ext=0)),
            ("msvc_2p18_K64_ord", dict(mode="B", gen="msvc", shuf="im,ij,dm,im2", seed_lo=0, seed_hi=1 << 18, tn=ncore, K=64, ext=0)),
            ("ansi_2p18_K64_ord", dict(mode="B", gen="ansi", shuf="im,dm",        seed_lo=0, seed_hi=1 << 18, tn=ncore, K=64, ext=0)),
            ("mt_2p18_K64_ord",   dict(mode="B", gen="mt",   shuf="d3,d2",        seed_lo=0, seed_hi=1 << 18, tn=ncore, K=64, ext=0)),
            ("pm_2p22_K42_ord",   dict(mode="B", gen="pm",   shuf="df,if,uf,dr", seed_lo=1, seed_hi=1 << 22, tn=ncore, K=42, ext=0)),
            ("msvc_2p22_K42_ord", dict(mode="B", gen="msvc", shuf="im,ij,dm,im2", seed_lo=0, seed_hi=1 << 22, tn=ncore, K=42, ext=0)),
            ("pm_2p14_K42_ext",   dict(mode="B", gen="pm",   shuf="df,if",        seed_lo=1, seed_hi=1 << 14, tn=ncore, K=42, ext=1)),
            ("msvc_2p14_K42_ext", dict(mode="B", gen="msvc", shuf="im,ij",        seed_lo=0, seed_hi=1 << 14, tn=ncore, K=42, ext=1)),
        ]

        res = {
            "hashes": {
                "corpus.json": sha(raw_c),
                "lbscan_omit.cpp": sha((HERE / "lbscan_omit.cpp").read_bytes()),
                "ops.bin": sha(ops_blob),
                "PLAN.md": sha((HERE / "PLAN.md").read_bytes()),
                "part1.py": sha(Path(__file__).read_bytes()),
            },
            "cross_check": xcheck,
            "plants": plants_rep,
            "tiers": {},
        }

        for tname, kw in tiers:
            rec = {}
            for dname, cfile in [("Eyes", "eyes.txt"), ("control", "ctrl.txt")]:
                t0 = time.monotonic()
                engine(corpus=cfile, out="h.txt", threads=12, **kw)
                hits, stats, best = parse_hits(td / "h.txt")
                pairs = stats["decks"] if kw["mode"] == "A" else stats["decks"] * stats["clocks"]
                triples = pairs * 3 * stats["tn"]
                rec[dname] = dict(hits=len(hits), best=stats["best"], pairs=pairs, triples=triples,
                                  seconds=stats["seconds"], wall=round(time.monotonic() - t0, 2),
                                  best_key=best, hit_list=[list(h[:7]) for h in hits[:10]])
                print(f"[{tname}] {dname:7s}: hits={len(hits)} best={stats['best']} "
                      f"triples={triples:.2e} ({stats['seconds']}s)", flush=True)
                if hits and dname == "Eyes":
                    (HERE / f"hits_{tname}.txt").write_bytes((td / "h.txt").read_bytes())
            res["tiers"][tname] = rec
            (HERE / "part1_result.json").write_text(json.dumps(res, indent=2), encoding="utf-8")

        print("PART 1 OMIT_PREV DONE")


if __name__ == "__main__":
    main()

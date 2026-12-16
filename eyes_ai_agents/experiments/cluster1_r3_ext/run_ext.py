"""Tracks A, B, C: Arbitrary-deck (S_83) Cluster-1 (H5 + W1S) screen of extended R3 rules:
  - Track A: Non-zero trigger slot j != 0 (space-last j=K-1 & all j in 1..K-1)
  - Track B: Non-cyclic normal step A (reflections, affine, shifted dense shuffles)
  - Track C1: Counter / word-length triggers B(wlen) (R2, arbitrary raw-25 fork deck)
  - Track C2: Alternating 2-phase triggers (B_0, B_1) (arbitrary raw-25 fork deck)

Every SAT hit is replayed literally and checked across all 9 panels.
Includes a stratified global-relabeling invariance audit across all tracks.
"""
import gzip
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
    CORPUS_JSON, HERE, IMAGE, N, OPS_BIN, OPS_JSON, ROOT,
    build_n1048_G, compose, dec_ext, fmt_corpus, fmt_rule, inv_p, parse_out, rot, sha,
)

DENSE_CATS = {"faro", "faro82", "mongean", "milk", "josephus", "piles", "pow", "exp"}
NODE_CAP = 100_000_000
BATCH_SIZE = 2000


def build_wlen_ext(family: str, s: int, j: int, K: int, wcap: int = 25) -> list[list[int]]:
    """24 concrete 1-line authorable counter/word-length trigger families B[0..wcap-1]."""
    A = rot(s)
    ident = list(range(N))
    tab = []
    for w in range(wcap):
        if family == "rev_prefix_post":
            L = min(N, max(2, w + 2))
            x = list(range(L - 1, -1, -1)) + list(range(L, N))
            B = compose(A, x)
        elif family == "rev_prefix_pre":
            L = min(N, max(2, w + 2))
            x = list(range(L - 1, -1, -1)) + list(range(L, N))
            B = compose(x, A)
        elif family == "rev_prefix_2w_post":
            L = min(N, max(2, 2 * w + 2))
            x = list(range(L - 1, -1, -1)) + list(range(L, N))
            B = compose(A, x)
        elif family == "rev_prefix_2w_pre":
            L = min(N, max(2, 2 * w + 2))
            x = list(range(L - 1, -1, -1)) + list(range(L, N))
            B = compose(x, A)
        elif family == "rev_tail_w_post":
            L = min(N, max(2, w + 2))
            x = list(range(N - L)) + list(range(N - 1, N - L - 1, -1))
            B = compose(A, x)
        elif family == "rev_tail_w_pre":
            L = min(N, max(2, w + 2))
            x = list(range(N - L)) + list(range(N - 1, N - L - 1, -1))
            B = compose(x, A)
        elif family == "swap_j_w_post":
            t = (j + 1 + (w % (N - 1))) % N
            x = ident[:]; x[j], x[t] = x[t], x[j]
            B = compose(A, x)
        elif family == "swap_j_w_pre":
            t = (j + 1 + (w % (N - 1))) % N
            x = ident[:]; x[j], x[t] = x[t], x[j]
            B = compose(x, A)
        elif family == "swap_0_Kplusw_post":
            t = (K + w) % N
            if t == j: t = (t + 1) % N
            x = ident[:]; x[j], x[t] = x[t], x[j]
            B = compose(A, x)
        elif family == "move_w_front_post":
            t = (w % (N - 1)) + 1
            x = [t] + [i for i in range(N) if i != t]
            B = compose(A, x)
        elif family == "move_w_back_post":
            t = w % (N - 1)
            x = [i for i in range(N) if i != t] + [t]
            B = compose(A, x)
        elif family == "piles_w_post":
            m = 2 + (w % 10)
            st = [[] for _ in range(m)]
            for idx in range(N): st[idx % m].append(idx)
            B = compose(A, [v for col in st for v in col])
        elif family == "piles_w_pre":
            m = 2 + (w % 10)
            st = [[] for _ in range(m)]
            for idx in range(N): st[idx % m].append(idx)
            B = compose([v for col in st for v in col], A)
        elif family == "piles_w_rev_post":
            m = 2 + (w % 10)
            st = [[] for _ in range(m)]
            for idx in range(N): st[idx % m].append(idx)
            B = compose(A, [v for col in st for v in col[::-1]])
        elif family == "pow_mongean":
            g = build_n1048_G("MONGEAN", s)
            x = ident[:]
            for _ in range((w % 4) + 1): x = compose(x, g)
            B = x
        elif family == "pow_faro82":
            g = build_n1048_G("FARO82", s)
            x = ident[:]
            for _ in range((w % 4) + 1): x = compose(x, g)
            B = x
        elif family == "pow_revtail":
            g = build_n1048_G("REV_TAIL", s)
            x = ident[:]
            for _ in range((w % 4) + 1): x = compose(x, g)
            B = x
        elif family == "pow_inv83":
            g = build_n1048_G("INV83", s)
            x = ident[:]
            for _ in range((w % 4) + 1): x = compose(x, g)
            B = x
        elif family == "aff_w_mult":
            u = 2 + (w % 80)
            B = [(u * i + s) % N for i in range(N)]
        elif family == "aff_w_alt_refl":
            u = N - 1 if (w % 2 == 0) else 2
            B = [(u * i + s) % N for i in range(N)]
        elif family == "rot_plus_rev_w":
            L = min(N, max(2, w + 2))
            x = list(range(L - 1, -1, -1)) + list(range(L, N))
            B = compose(rot((s + w) % N), x)
        elif family == "cut_rev_w":
            c = (s + w) % N
            B = list(range(c, N)) + list(range(c - 1, -1, -1))
        elif family == "josephus_w":
            k = 2 + (w % 11)
            live = list(range(N)); x = []; at = 0
            while live:
                at = (at + k - 1) % len(live)
                x.append(live.pop(at))
            B = compose(A, x)
        elif family == "mongean_rot_w":
            g = build_n1048_G("MONGEAN", s)
            B = compose(rot(w % N), g)
        else:
            raise ValueError(family)
        assert sorted(B) == list(range(N))
        tab.append(B)
    return tab


def build_catalogs() -> dict[str, tuple[int, float, list[dict]]]:
    """Return dict: track -> (useOpen, secCap, list_of_rule_dicts)."""
    blob = OPS_BIN.read_bytes()
    meta = json.loads(OPS_JSON.read_text())
    ops = [list(blob[i:i + N]) for i in range(0, len(blob), N)]
    ncore = meta["ncore"]
    names = meta["names"]
    name_to_op = {names[i]: ops[i] for i in range(ncore)}

    def piles_op(m: int) -> list[int]:
        st = [[] for _ in range(m)]
        for idx in range(N): st[idx % m].append(idx)
        return [v for col in st for v in col]

    def canon_triggers(K: int, s: int) -> list[tuple[str, list[int]]]:
        A = rot(s)
        out = [
            ("REV_TAIL", build_n1048_G("REV_TAIL", s)),
            ("FARO82", build_n1048_G("FARO82", s)),
            ("MONGEAN", build_n1048_G("MONGEAN", s)),
            ("INV83", build_n1048_G("INV83", s)),
            ("faro41t_post", compose(A, name_to_op["faro 41 top"])),
            ("faro41b_post", compose(A, name_to_op["faro 41 bottom"])),
            ("milk_a_post", compose(A, name_to_op["milk a"])),
            ("milk_b_post", compose(A, name_to_op["milk b"])),
            ("rev_K_post", compose(A, list(range(K - 1, -1, -1)) + list(range(K, N)))),
            ("piles2_post", compose(A, piles_op(2))),
            ("piles3_post", compose(A, piles_op(3))),
            ("piles4_post", compose(A, piles_op(4))),
        ]
        return out

    # --- Track A: Non-zero trigger slot j != 0 ---
    track_a = []
    seen_a = set()

    # A1: K=37, j=36 (space-last), s in 37..46, all 609 dense core ops x 3 forms (universal no-double)
    for s in range(37, 47):
        A = rot(s)
        for oi in range(ncore):
            nm = names[oi]
            cat = nm.split()[0]
            if cat not in DENSE_CATS:
                continue
            X = ops[oi]
            for fidx, B in enumerate((X, compose(A, X), compose(X, A))):
                if 36 in B[:37] or compose(A, B) == compose(B, A):
                    continue
                key = (37, 36, s, tuple(B))
                if key in seen_a: continue
                seen_a.add(key)
                track_a.append(dict(sub="A1_j36_dense", label=f"{nm}|f{fidx}|s{s}|K37|j36",
                                    kind=0, K=37, trig=36, U0=A, Btab=[B]))

    # A2: K=27, j=26 (space-last), s in 27..56, 12 canonical triggers (universal no-double)
    for s in range(27, 57):
        A = rot(s)
        for tname, B in canon_triggers(27, s):
            if 26 in B[:27] or compose(A, B) == compose(B, A):
                continue
            key = (27, 26, s, tuple(B))
            if key in seen_a: continue
            seen_a.add(key)
            track_a.append(dict(sub="A2_j26_canon", label=f"{tname}|s{s}|K27|j26",
                                kind=0, K=27, trig=26, U0=A, Btab=[B]))

    # A3: ALL trigger slots j in 1..K-1 for 8 flagship triggers at K=37 (s in 37..46) & K=27 (s in 27..41)
    for K, s_range in ((37, range(37, 47)), (27, range(27, 42))):
        for s in s_range:
            A = rot(s)
            flags = canon_triggers(K, s)[:8]
            for j in range(1, K):
                for tname, B in flags:
                    if j in B[:K] or compose(A, B) == compose(B, A):
                        continue
                    key = (K, j, s, tuple(B))
                    if key in seen_a: continue
                    seen_a.add(key)
                    track_a.append(dict(sub=f"A3_allj_K{K}", label=f"{tname}|s{s}|K{K}|j{j}",
                                        kind=0, K=K, trig=j, U0=A, Btab=[B]))

    # --- Track B: Non-cyclic normal step A ---
    track_b = []
    seen_b = set()
    # Non-cyclic A candidates:
    # (1) Affine reflections a=82, b in valid no-double offsets + multiplicative affine a in {2,3,4,5,7,11,41,81}
    # (2) Shifted dense shuffles R_s o X where X is from 20 canonical dense shuffles and A[1..K-1] disjoint [0,K)
    dense_A_list = [
        (nm, name_to_op[nm]) for nm in (
            "faro 41 top", "faro 41 top^-1", "faro 41 bottom", "faro 42 top",
            "faro82 keep0 a", "faro82 keep0 a^-1", "mongean a", "mongean a^-1",
            "mongean b", "milk a", "milk b",
            "josephus 2", "josephus 3", "josephus 5", "pow 81", "pow 3",
        ) if nm in name_to_op
    ] + [(f"piles_{m}", piles_op(m)) for m in (2, 3, 4, 5)]
    for K, trig_list in ((27, (0, 26)), (37, (0,))):
        A_cands = []
        # Reflections (a=82): A[i] = (82*i + b) % 83 -> A([0..K-1]) = [b-K+1 .. b] mod 83; disjoint [0..K-1] iff b in [2K-1 .. 82]
        for b in range(2 * K - 1, N):
            A_cands.append((f"refl_b{b}", [(82 * i + b) % N for i in range(N)]))
        # Multiplicative affine (a in 2..81) with A([0..K-1]) disjoint [0..K-1] (sample b where valid)
        for a in (2, 3, 4, 5, 7, 11, 20, 41, 42, 62, 81):
            for b in range(N):
                A = [(a * i + b) % N for i in range(N)]
                if all(v >= K for v in A[:K]):
                    A_cands.append((f"aff_{a}_{b}", A))
                    break
        # Shifted dense shuffles with A([1..K-1]) disjoint [0..K-1] (or at least 3 shifts with minimal overlap)
        for aname, X in dense_A_list:
            hits_no_dbl = 0
            for s in range(N):
                A = compose(rot(s), X)
                if all(v >= K for v in A[1:K]):
                    A_cands.append((f"{aname}_rot{s}", A))
                    hits_no_dbl += 1
                    if hits_no_dbl >= 4:
                        break
            if hits_no_dbl == 0:
                # Take 2 canonical shifts even if incidental no-double
                for s in (37, 41) if K == 37 else (29, 37):
                    A_cands.append((f"{aname}_rot{s}", compose(rot(s), X)))

        B_specs = [
            ("R37", rot(37)), ("R41", rot(41)), ("R29", rot(29)),
            ("MONGEAN", build_n1048_G("MONGEAN", 37)),
            ("FARO82", build_n1048_G("FARO82", 37)),
            ("REV_TAIL", build_n1048_G("REV_TAIL", 37)),
            ("INV83", build_n1048_G("INV83", 37)),
            ("rev_K", list(range(K - 1, -1, -1)) + list(range(K, N))),
            ("swap01", [1, 0] + list(range(2, N))),
            ("milk_a", name_to_op["milk a"]),
            ("faro41t", name_to_op["faro 41 top"]),
            ("piles3", piles_op(3)),
        ]
        for aname, A in A_cands:
            A_inv = inv_p(A)
            A_sq = compose(A, A)
            for j in trig_list:
                for bname, B_raw in B_specs + [("A_inv", A_inv), ("A_sq", A_sq)]:
                    for B, tag in ((B_raw, bname), (compose(A, B_raw), f"A_{bname}")):
                        if compose(A, B) == compose(B, A):
                            continue
                        if j in B[:K]:
                            continue
                        key = (K, j, tuple(A), tuple(B))
                        if key in seen_b: continue
                        seen_b.add(key)
                        track_b.append(dict(sub=f"B_K{K}_j{j}", label=f"{aname}|{tag}|K{K}|j{j}",
                                            kind=0, K=K, trig=j, U0=A, Btab=[B]))

    # --- Track C1: Counter / word-length triggers B(wlen) ---
    wlen_fams = [
        "rev_prefix_post", "rev_prefix_pre", "rev_prefix_2w_post", "rev_prefix_2w_pre",
        "rev_tail_w_post", "rev_tail_w_pre", "swap_j_w_post", "swap_j_w_pre",
        "swap_0_Kplusw_post", "move_w_front_post", "move_w_back_post",
        "piles_w_post", "piles_w_pre", "piles_w_rev_post",
        "pow_mongean", "pow_faro82", "pow_revtail", "pow_inv83",
        "aff_w_mult", "aff_w_alt_refl", "rot_plus_rev_w", "cut_rev_w",
        "josephus_w", "mongean_rot_w",
    ]
    track_c1 = []
    for K, s_range, j_list in ((27, range(27, 42), (0, 26)), (37, range(37, 47), (0, 36))):
        for fam in wlen_fams:
            for s in s_range:
                A = rot(s)
                for j in j_list:
                    Btab = build_wlen_ext(fam, s, j, K, 25)
                    track_c1.append(dict(sub=f"C1_K{K}_j{j}", label=f"{fam}|s{s}|K{K}|j{j}",
                                         kind=2, K=K, trig=j, U0=A, Btab=Btab))

    # --- Track C2: Alternating 2-phase triggers (B_0, B_1) ---
    track_c2 = []
    seen_c2 = set()
    # (1) (B, B^-1) for 60 diverse dense core ops x s in 37..46 (K=37) and s in 27..41 (K=27)
    dense_ids = [i for i in range(ncore) if names[i].split()[0] in DENSE_CATS]
    step_pick = max(1, len(dense_ids) // 60)
    picked_dense = dense_ids[::step_pick][:60]
    for K, s_range in ((27, range(27, 42)), (37, range(37, 47))):
        for s in s_range:
            A = rot(s)
            for oi in picked_dense:
                B0 = compose(A, ops[oi])
                B1 = inv_p(B0)
                if B0 == B1 or 0 in B0[:K] or 0 in B1[:K]:
                    continue
                if compose(A, B0) == compose(B0, A):
                    continue
                key = (K, s, tuple(B0), tuple(B1))
                if key in seen_c2: continue
                seen_c2.add(key)
                track_c2.append(dict(sub=f"C2_inv_K{K}", label=f"{names[oi]}_inv|s{s}|K{K}",
                                     kind=1, K=K, trig=0, U0=A, Btab=[B0, B1]))
            # (2) All ordered pairs of top 10 canonical triggers
            c10 = canon_triggers(K, s)[:10]
            for i0, (n0, B0) in enumerate(c10):
                if 0 in B0[:K]: continue
                for i1, (n1, B1) in enumerate(c10):
                    if i0 == i1 or 0 in B1[:K]: continue
                    key = (K, s, tuple(B0), tuple(B1))
                    if key in seen_c2: continue
                    seen_c2.add(key)
                    track_c2.append(dict(sub=f"C2_pair_K{K}", label=f"{n0}+{n1}|s{s}|K{K}",
                                         kind=1, K=K, trig=0, U0=A, Btab=[B0, B1]))

    return {
        "A":  (1, 30.0, track_a),
        "B":  (1, 30.0, track_b),
        "C2": (0, 30.0, track_c2),
        "C1": (0, 45.0, track_c1),
    }


def check_full(deck: list[int], full: dict, r: dict, st0: int, is_init: bool) -> dict:
    out = {}
    for nm, seq in full.items():
        if is_init:
            ok, hs, _ = dec_ext(deck, seq[1:], r["kind"], r["K"], r["trig"], r["U0"], r["Btab"], 0)
            out[nm] = dict(ok=ok, decoded=len(hs), total=len(seq) - 1)
        elif nm in ("W1", "E2", "E1"):
            ok, hs, _ = dec_ext(deck, seq[25:], r["kind"], r["K"], r["trig"], r["U0"], r["Btab"], st0)
            out[nm] = dict(ok=ok, decoded=len(hs), total=len(seq) - 25)
    return out


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1, e2 = full["W1"][1:], full["E2"][1:]
    rho = random.Random(122202).sample(range(N), N)
    w1_ren = [rho[x] for x in w1]
    e2_ren = [rho[x] for x in e2]

    catalogs = build_catalogs()
    counts_str = {k: len(v[2]) for k, v in catalogs.items()}
    total_rules = sum(counts_str.values())
    print(f"Extended catalog built: total={total_rules} {counts_str}", flush=True)

    result = {
        "hashes": {
            "corpus.json": sha(raw),
            "c1ext.cpp": sha((HERE / "c1ext.cpp").read_bytes()),
            "ops.bin": sha(OPS_BIN.read_bytes()),
            "PLAN.md": sha((HERE / "PLAN.md").read_bytes()),
            "run_ext.py": sha(Path(__file__).read_bytes()),
        },
        "total_rules": total_rules,
        "node_cap": NODE_CAP,
        "tracks": {},
        "sats": [],
        "caps": [],
        "invariance_audit": {},
    }

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1ext.cpp").write_bytes((HERE / "c1ext.cpp").read_bytes())

        def run_docker(args, timeout=7200):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "c1ext.cpp", "-o", "c1ext"])
        (td / "corpus_eyes").write_text(fmt_corpus(w1, e2))
        (td / "corpus_ren").write_text(format_ren := fmt_corpus(w1_ren, e2_ren))

        inv_samples = {}
        rng_inv = random.Random(122205)

        for tkey in ("A", "B", "C2", "C1"):
            use_open, sec_cap, rules = catalogs[tkey]
            t_start = time.monotonic()
            all_lines = []
            counts = Counter()
            by_sub = {}
            tier_sats = []
            tier_caps = []
            rsecs = []
            bsize = 500 if tkey == "C1" else BATCH_SIZE

            for off in range(0, len(rules), bsize):
                chunk = rules[off:off + bsize]
                rtxt = "".join(fmt_rule(off + i, r["kind"], r["K"], r["trig"], r["U0"], r["Btab"])
                               for i, r in enumerate(chunk))
                (td / "rules").write_text(rtxt)
                b0 = time.monotonic()
                run_docker(["/w/c1ext", "corpus_eyes", "rules", "out", use_open, 1, NODE_CAP, sec_cap, 12])
                bwall = time.monotonic() - b0
                out_txt = (td / "out").read_text()
                rows = parse_out(out_txt)
                assert len(rows) == len(chunk)
                all_lines.extend(out_txt.splitlines())

                bc = Counter()
                for row, spec in zip(rows, chunk):
                    st = row["status"]
                    counts[st] += 1; bc[st] += 1
                    by_sub.setdefault(spec["sub"], Counter())[st] += 1
                    rsecs.append(row["seconds"])
                    if st == 1:
                        # Literal independent replay
                        if use_open:
                            okW, hsW, _ = dec_ext(row["init_deck"], w1[:95], spec["kind"], spec["K"],
                                                  spec["trig"], spec["U0"], spec["Btab"], 0)
                            okE, hsE, _ = dec_ext(row["init_deck"], e2[:61], spec["kind"], spec["K"],
                                                  spec["trig"], spec["U0"], spec["Btab"], 0)
                            assert okW and okE and hsW[:24] == hsE[:24] and hsW[28:56] == hsE[33:61] and hsW[32:65] == hsW[62:95]
                            fchk = check_full(row["init_deck"], full, spec, 0, True)
                        else:
                            okW, hsW, _ = dec_ext(row["fork_deck"], w1[24:95], spec["kind"], spec["K"],
                                                  spec["trig"], spec["U0"], spec["Btab"], row["st0"])
                            okE, hsE, _ = dec_ext(row["fork_deck"], e2[24:61], spec["kind"], spec["K"],
                                                  spec["trig"], spec["U0"], spec["Btab"], row["st0"])
                            assert okW and okE and hsW[4:32] == hsE[9:37] and hsW[8:41] == hsW[38:71]
                            fchk = check_full(row["fork_deck"], full, spec, row["st0"], False)
                        hrec = dict(track=tkey, id=row["id"], label=spec["label"], sub=spec["sub"],
                                    kind=spec["kind"], K=spec["K"], trig=spec["trig"],
                                    st0=row["st0"], mw=row["mw"], me=row["me"],
                                    init_deck=row["init_deck"], fork_deck=row["fork_deck"],
                                    full_check=fchk, nodes=row["nodes"], seconds=round(row["seconds"], 3))
                        tier_sats.append(hrec)
                        result["sats"].append(hrec)
                    elif st == 2:
                        crec = dict(track=tkey, id=row["id"], label=spec["label"], sub=spec["sub"],
                                    K=spec["K"], trig=spec["trig"], fork_surv=row["fork_surv"],
                                    nodes=row["nodes"], seconds=round(row["seconds"], 3))
                        tier_caps.append(crec)
                        result["caps"].append(crec)

                print(f"[{tkey}] batch {off}..{off + len(chunk)}/{len(rules)} ({bwall:.1f}s): "
                      f"NO={bc[0]} SAT={bc[1]} CAP={bc[2]} | cum SAT={counts[1]} CAP={counts[2]}",
                      flush=True)

            raw_rec = ("\n".join(all_lines) + "\n").encode("ascii")
            (HERE / f"track_{tkey}_out.txt.gz").write_bytes(gzip.compress(raw_rec, mtime=0))
            rsecs.sort()
            wall = time.monotonic() - t_start
            result["tracks"][tkey] = dict(
                n_rules=len(rules),
                use_open=use_open,
                sec_cap=sec_cap,
                wall_seconds=round(wall, 2),
                NO=counts[0], SAT=counts[1], CAP=counts[2],
                by_sub={k: {str(st): c for st, c in v.items()} for k, v in sorted(by_sub.items())},
                med_rule_sec=round(rsecs[len(rsecs) // 2], 4),
                p95_rule_sec=round(rsecs[int(0.95 * len(rsecs))], 4),
                max_rule_sec=round(rsecs[-1], 3),
                out_sha=sha(raw_rec),
            )
            print(f"=== TRACK {tkey} COMPLETE ({wall:.1f}s): NO={counts[0]} SAT={counts[1]} CAP={counts[2]} "
                  f"med={result['tracks'][tkey]['med_rule_sec']}s max={result['tracks'][tkey]['max_rule_sec']}s ===",
                  flush=True)
            (HERE / "ext_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

            # Stratified invariance sample per track (80 rules + any SAT + up to 20 CAP)
            picks = set(rng_inv.sample(range(len(rules)), min(80, len(rules))))
            for x in tier_sats: picks.add(x["id"])
            for x in tier_caps[:20]: picks.add(x["id"])
            emap = {r["id"]: r for r in parse_out("\n".join(all_lines))}
            inv_samples[tkey] = (use_open, sec_cap, [(idx, rules[idx], emap[idx]) for idx in sorted(picks)])

        # Run global-relabeling invariance audit per track
        inv_tot = inv_st = inv_nd = 0
        inv_by_track = {}
        for tkey, (uo, scap, items) in inv_samples.items():
            rtxt = "".join(fmt_rule(i, spec["kind"], spec["K"], spec["trig"], spec["U0"], spec["Btab"])
                           for i, (_, spec, _) in enumerate(items))
            (td / "rules_inv").write_text(rtxt)
            run_docker(["/w/c1ext", "corpus_ren", "rules_inv", "out_inv", uo, 1, NODE_CAP, scap, 12])
            irows = parse_out((td / "out_inv").read_text())
            st_ok = sum(r_ren["status"] == r_eye["status"] for r_ren, (_, _, r_eye) in zip(irows, items))
            nd_ok = sum(r_ren["status"] == r_eye["status"] and r_ren["fork_surv"] == r_eye["fork_surv"]
                        and r_ren["nodes"] == r_eye["nodes"]
                        for r_ren, (_, _, r_eye) in zip(irows, items))
            inv_by_track[tkey] = dict(checked=len(items), status_match=st_ok, exact_node_match=nd_ok)
            inv_tot += len(items); inv_st += st_ok; inv_nd += nd_ok
        result["invariance_audit"] = dict(total=inv_tot, status_match=inv_st, exact_node_match=inv_nd,
                                          by_track=inv_by_track)
        print(f"INVARIANCE AUDIT: {inv_st}/{inv_tot} status match, {inv_nd}/{inv_tot} exact node match", flush=True)
        (HERE / "ext_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print("ALL TRACKS DONE", flush=True)


if __name__ == "__main__":
    main()

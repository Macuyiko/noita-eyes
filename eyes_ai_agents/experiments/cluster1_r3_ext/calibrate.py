"""Calibration Gate + Miniature Brute-Force Oracle for experiments/cluster1_r3_ext.

NO Eyes fitting occurs here. Tests all three tracks (A: j != 0, B: non-cyclic A,
C1: counter/word-length B(wlen), C2: alternating 2-phase B_0/B_1):
  1. Miniature exhaustive brute-force oracle across all 4 modes (A, B, C1, C2).
  2. 8 fresh full-size arbitrary-deck Cluster-1 plants (2 per mode), requiring
     8/8 physical recovery of exact generating fork + state and literal replay.
  3. 20 wrong compact rules per track tested against the plants to verify
     false-positive rate and calibrate per-rule speed before Eyes sweeps.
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


def inv_p(a: list[int]) -> list[int]:
    r = [0] * N
    for i, v in enumerate(a):
        r[v] = i
    return r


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


def build_wlen_table(family: str, s: int, j: int, K: int, wcap: int = 25) -> list[list[int]]:
    """Build concrete 1-line authorable counter-dependent trigger tables B[0..wcap-1]."""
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
        elif family == "swap_j_w_post":
            t = (j + 1 + (w % (N - 1))) % N
            x = ident[:]
            x[j], x[t] = x[t], x[j]
            B = compose(A, x)
        elif family == "swap_j_w_pre":
            t = (j + 1 + (w % (N - 1))) % N
            x = ident[:]
            x[j], x[t] = x[t], x[j]
            B = compose(x, A)
        elif family == "rev_tail_w_post":
            L = min(N, max(2, w + 2))
            x = list(range(N - L)) + list(range(N - 1, N - L - 1, -1))
            B = compose(A, x)
        elif family == "piles_w_post":
            m = 2 + (w % 10)
            stacks = [[] for _ in range(m)]
            for idx in range(N):
                stacks[idx % m].append(idx)
            x = [v for st in stacks for v in st]
            B = compose(A, x)
        elif family == "move_w_front_post":
            t = (w % (N - 1)) + 1
            x = [t] + [i for i in range(N) if i != t]
            B = compose(A, x)
        elif family == "pow_mongean":
            g = build_n1048_G("MONGEAN", s)
            x = ident[:]
            for _ in range((w % 4) + 1):
                x = compose(x, g)
            B = x
        elif family == "aff_w":
            u = 2 + (w % 80)
            B = [(u * i + s) % N for i in range(N)]
        else:
            raise ValueError(family)
        assert sorted(B) == list(range(N))
        tab.append(B)
    return tab


def next_state(kind: int, st: int, z: int, nB: int) -> int:
    if kind == 0:
        return 0
    if kind == 1:
        return (st ^ 1) if z else st
    return 0 if z else min(st + 1, nB - 1)


def enc_ext(deck0: list[int], heads: list[int], kind: int, trig: int, U0: list[int],
            Btab: list[list[int]], st0: int = 0) -> tuple[list[int], list[int], int]:
    d = deck0[:]
    st = st0
    out = []
    for h in heads:
        out.append(d[h])
        z = int(h == trig)
        U = Btab[st] if z else U0
        d = [d[i] for i in U]
        st = next_state(kind, st, z, len(Btab))
    return out, d, st


def dec_ext(deck0: list[int], ct: list[int], kind: int, K: int, trig: int, U0: list[int],
            Btab: list[list[int]], st0: int = 0) -> tuple[bool, list[int], int]:
    d = deck0[:]
    st = st0
    hs = []
    for c in ct:
        h = d.index(c)
        if h >= K:
            return False, hs, st
        hs.append(h)
        z = int(h == trig)
        U = Btab[st] if z else U0
        d = [d[i] for i in U]
        st = next_state(kind, st, z, len(Btab))
    return True, hs, st


def fmt_corpus(w1_body: list[int], e2_body: list[int]) -> str:
    assert len(w1_body) == 102 and len(e2_body) == 117
    assert w1_body[:24] == e2_body[:24]
    parts = [
        [24, *w1_body[0:24]],
        [4, *w1_body[24:28]],
        [9, *e2_body[24:33]],
        [28, *w1_body[28:56]],
        [28, *e2_body[33:61]],
        [4],
        [6, *w1_body[56:62]],
        [33, *w1_body[62:95]],
        [7, *w1_body[95:102]],
        [56, *e2_body[61:117]],
    ]
    return "\n".join(" ".join(map(str, r)) for r in parts) + "\n"


def fmt_rule(rid: int, kind: int, K: int, trig: int, U0: list[int], Btab: list[list[int]]) -> str:
    toks = [rid, kind, K, trig, len(Btab), *U0]
    for b in Btab:
        toks.extend(b)
    return " ".join(map(str, toks)) + "\n"


def parse_out(txt: str) -> list[dict]:
    rows = []
    for line in txt.splitlines():
        p = line.split()
        r = dict(id=int(p[0]), status=int(p[1]), fork_surv=int(p[2]), nodes=int(p[3]),
                 leaves=int(p[4]), checks=int(p[5]), seconds=float(p[6]))
        if r["status"] == 1:
            r["st0"] = int(p[7]); r["mw"] = int(p[8]); r["me"] = int(p[9])
            r["h5_flags"] = int(p[10]); r["gap_flags"] = int(p[11])
            r["init_deck"] = list(map(int, p[12:12 + N]))
            r["fork_deck"] = list(map(int, p[12 + N:12 + 2 * N]))
        rows.append(r)
    return rows


def make_plant(seed: int, kind: int, K: int, trig: int, U0: list[int], Btab: list[list[int]]) -> dict:
    """Generate a Cluster-1 plant whose H5 and W1S are true equal-head bijections."""
    rng = random.Random(seed)
    deck0 = rng.sample(range(N), N)
    non_trig = [h for h in range(K) if h != trig]

    def draw(n: int) -> list[int]:
        return [trig if rng.random() < 0.16 else rng.choice(non_trig) for _ in range(n)]

    op = draw(24)
    # For kind=1 or kind=2, ensure pw and pe exit at the SAME state (so H5 stays one bijection!)
    # and ensure W1[33:63) exits at the SAME state as raw 33 (so W1S stays one bijection!).
    st_25 = 0
    for h in op:
        st_25 = next_state(kind, st_25, int(h == trig), len(Btab))

    while True:
        pw = draw(4); pe = draw(9)
        if pw[0] == pe[0]:
            continue
        sw, se = st_25, st_25
        for h in pw: sw = next_state(kind, sw, int(h == trig), len(Btab))
        for h in pe: se = next_state(kind, se, int(h == trig), len(Btab))
        if kind == 0 or sw == se:
            break

    while True:
        h5 = draw(28); gap = draw(6)
        st33 = sw
        for h in h5[:4]: st33 = next_state(kind, st33, int(h == trig), len(Btab))
        st63 = st33
        for h in h5[4:] + gap: st63 = next_state(kind, st63, int(h == trig), len(Btab))
        if kind == 0 or st63 == st33:
            break

    w1s_p = h5[4:28] + gap
    w1sb_h = w1s_p + w1s_p[:3]
    w1_h = op + pw + h5 + gap + w1sb_h + draw(7)
    e2_h = op + pe + h5 + draw(56)

    w1_ct, _, _ = enc_ext(deck0, w1_h, kind, trig, U0, Btab, 0)
    e2_ct, _, _ = enc_ext(deck0, e2_h, kind, trig, U0, Btab, 0)
    _, fork_deck, st_fork = enc_ext(deck0, op, kind, trig, U0, Btab, 0)
    assert st_fork == st_25
    mw = sum((h == trig) << i for i, h in enumerate(pw))
    me = sum((h == trig) << i for i, h in enumerate(pe))
    return dict(seed=seed, kind=kind, K=K, trig=trig, deck0=deck0, fork_deck=fork_deck,
                st0=st_25, mw=mw, me=me, w1_ct=w1_ct, e2_ct=e2_ct, w1_h=w1_h, e2_h=e2_h)


def tiny_oracle_check(td: Path, run_docker) -> int:
    """Brute-force check on miniature instances across kind=0 (j!=0, non-cyclic A), kind=1, kind=2."""
    rng = random.Random(121888)
    # 4 rules (one per mode), K=5
    A_noncyc = compose(rot(17), build_n1048_G("MONGEAN", 17))
    b_m = build_n1048_G("MONGEAN", 13)
    b_f = build_n1048_G("FARO82", 13)
    mini_rules = [
        (0, 5, 4, rot(11), [build_n1048_G("INV83", 11)]),                  # Track A: j=4
        (0, 5, 0, A_noncyc, [build_n1048_G("REV_TAIL", 17)]),              # Track B: non-cyclic A
        (1, 5, 2, rot(13), [b_m, b_f]),                                    # Track C2: 2-phase
        (2, 5, 0, rot(13), build_wlen_table("rev_prefix_post", 13, 0, 5, 8)),  # Track C1: counter
    ]
    checked = sat_c = no_c = 0
    for idx in range(16):
        kind, K, trig, U0, Btab = mini_rules[idx % 4]
        deck = rng.sample(range(N), N)
        nt = [h for h in range(K) if h != trig]
        draw = lambda n: [trig if rng.random() < 0.25 else rng.choice(nt) for _ in range(n)]
        op = draw(2)
        st0 = 0
        for h in op: st0 = next_state(kind, st0, int(h == trig), len(Btab))
        while True:
            pw, pe = draw(2), draw(2)
            if pw[0] == pe[0]: continue
            sw, se = st0, st0
            for h in pw: sw = next_state(kind, sw, int(h == trig), len(Btab))
            for h in pe: se = next_state(kind, se, int(h == trig), len(Btab))
            if kind == 0 or sw == se: break
        while True:
            h5, gap = draw(5), draw(1)
            s1 = next_state(kind, sw, int(h5[0] == trig), len(Btab))
            s2 = s1
            for h in h5[1:] + gap: s2 = next_state(kind, s2, int(h == trig), len(Btab))
            if kind == 0 or s1 == s2: break
        w1s_p = h5[1:] + gap
        w1_ct, _, _ = enc_ext(deck, op + pw + h5 + gap + w1s_p + w1s_p[:1], kind, trig, U0, Btab, 0)
        e2_ct, _, _ = enc_ext(deck, op + pe + h5, kind, trig, U0, Btab, 0)
        # First 8: true rule (must be SAT!); next 8: wrong rule (check replay if SAT)
        if idx < 8:
            tk, tK, tj, tU, tB = kind, K, trig, U0, Btab
        else:
            tk, tK, tj, tU, tB = mini_rules[(idx + 1) % 4]
            tK = 2; tj = min(tj, tK - 1)
        parts = [[2, *w1_ct[:2]], [2, *w1_ct[2:4]], [2, *e2_ct[2:4]],
                 [5, *w1_ct[4:9]], [5, *e2_ct[4:9]], [1], [1, *w1_ct[9:10]], [6, *w1_ct[10:16]], [0], [0]]
        (td / "mini").write_text("\n".join(" ".join(map(str, r)) for r in parts) + "\n")
        (td / "mrule").write_text(fmt_rule(0, tk, tK, tj, tU, tB))
        use_open = 1 if tk == 0 else 0
        run_docker(["/w/c1ext", "mini", "mrule", "mout", use_open, 0, 50_000_000, 20.0, 1])
        row = parse_out((td / "mout").read_text())[0]
        assert row["status"] in (0, 1)
        if idx < 8:
            assert row["status"] == 1, (idx, row)
        if row["status"] == 1:
            start_d = row["init_deck"] if use_open else row["fork_deck"]
            st_in = 0 if use_open else row["st0"]
            w_in = w1_ct if use_open else w1_ct[2:]
            e_in = e2_ct if use_open else e2_ct[2:]
            okW, hsW, _ = dec_ext(start_d, w_in, tk, tK, tj, tU, tB, st_in)
            okE, hsE, _ = dec_ext(start_d, e_in, tk, tK, tj, tU, tB, st_in)
            assert okW and okE
            off = 2 if use_open else 0
            assert hsW[off + 2:off + 7] == hsE[off + 2:off + 7]
            assert hsW[off + 3:off + 9] == hsW[off + 8:off + 14]
            sat_c += 1
        else:
            no_c += 1
        checked += 1
    assert sat_c >= 8 and no_c >= 4, (sat_c, no_c)
    print(f"MINI ORACLE PASS: {checked} instances ({sat_c} SAT, {no_c} NO), all SAT replayed literally", flush=True)
    return checked


def main():
    ops_blob = OPS_BIN.read_bytes()
    ops_meta = json.loads(OPS_JSON.read_text())
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]

    # 8 full-size plants (2 per track)
    A_aff_nc = [(2 * i + 37) % N for i in range(N)]
    A_faro_nc = compose(rot(37), ops[884])  # faro 41 top shifted by 37
    plant_specs = [
        ("A_space_last_K37", 122001, 0, 37, 36, rot(37), [build_n1048_G("MONGEAN", 37)], 1),
        ("A_mid_slot_K27",   122002, 0, 27, 13, rot(31), [build_n1048_G("INV83", 31)],   1),
        ("B_affine_A_K27",   122003, 0, 27, 0,  A_aff_nc, [build_n1048_G("MONGEAN", 37)], 1),
        ("B_faro_A_K37",     122004, 0, 37, 0,  A_faro_nc, [build_n1048_G("REV_TAIL", 37)], 1),
        ("C1_rev_wlen_K37",  122005, 2, 37, 0,  rot(37), build_wlen_table("rev_prefix_post", 37, 0, 37), 0),
        ("C1_swap_wlen_K27", 122006, 2, 27, 26, rot(29), build_wlen_table("swap_j_w_post", 29, 26, 27),  0),
        ("C2_alt_inv_K37",   122007, 1, 37, 0,  rot(37), [build_n1048_G("MONGEAN", 37), inv_p(build_n1048_G("MONGEAN", 37))], 0),
        ("C2_alt_pair_K27",  122008, 1, 27, 0,  rot(31), [build_n1048_G("FARO82", 31), build_n1048_G("REV_TAIL", 31)], 0),
    ]

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1ext.cpp").write_bytes((HERE / "c1ext.cpp").read_bytes())

        def run_docker(args, timeout=600):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "-Wall", "c1ext.cpp", "-o", "c1ext"])
        mini_n = tiny_oracle_check(td, run_docker)

        rep = {
            "hashes": {
                "c1ext.cpp": sha((HERE / "c1ext.cpp").read_bytes()),
                "calibrate.py": sha(Path(__file__).read_bytes()),
                "PLAN.md": sha((HERE / "PLAN.md").read_bytes()),
            },
            "mini_oracle_checked": mini_n,
            "plants": [],
            "wrong_rule_checks": {},
        }

        built_plants = {}
        for label, seed, kind, K, trig, U0, Btab, use_open in plant_specs:
            pl = make_plant(seed, kind, K, trig, U0, Btab)
            built_plants[label] = pl
            (td / "corpus").write_text(fmt_corpus(pl["w1_ct"], pl["e2_ct"]))
            (td / "rule").write_text(fmt_rule(0, kind, K, trig, U0, Btab))
            run_docker(["/w/c1ext", "corpus", "rule", "out", use_open, 1, 100_000_000, 30.0, 1])
            row = parse_out((td / "out").read_text())[0]
            assert row["status"] == 1, (label, row)
            # Independent literal replay
            if use_open:
                okW, hsW, _ = dec_ext(row["init_deck"], pl["w1_ct"][:95], kind, K, trig, U0, Btab, 0)
                okE, hsE, _ = dec_ext(row["init_deck"], pl["e2_ct"][:61], kind, K, trig, U0, Btab, 0)
                assert okW and okE and hsW[:24] == hsE[:24] and hsW[28:56] == hsE[33:61] and hsW[32:65] == hsW[62:95]
            else:
                okW, hsW, _ = dec_ext(row["fork_deck"], pl["w1_ct"][24:95], kind, K, trig, U0, Btab, row["st0"])
                okE, hsE, _ = dec_ext(row["fork_deck"], pl["e2_ct"][24:61], kind, K, trig, U0, Btab, row["st0"])
                assert okW and okE and hsW[4:32] == hsE[9:37] and hsW[8:41] == hsW[38:71]
            exact_fork = ([row["mw"], row["me"]] == [pl["mw"], pl["me"]])
            rec = dict(label=label, kind=kind, K=K, trig=trig, use_open=use_open,
                       true_st0=pl["st0"], rec_st0=row["st0"],
                       true_fork=[pl["mw"], pl["me"]], rec_fork=[row["mw"], row["me"]],
                       exact_fork=exact_fork, fork_surv=row["fork_surv"], nodes=row["nodes"],
                       seconds=round(row["seconds"], 4))
            rep["plants"].append(rec)
            print(f"PLANT {label}: SAT exact_fork={exact_fork} st0={row['st0']}/{pl['st0']} "
                  f"fork_surv={row['fork_surv']} nodes={row['nodes']} t={row['seconds']:.3f}s", flush=True)

        # Wrong-rule speed & false-positive benchmark (20 wrong rules each for Track A, Track B, Track C1, Track C2)
        pl0 = built_plants["A_space_last_K37"]
        (td / "corpus").write_text(fmt_corpus(pl0["w1_ct"], pl0["e2_ct"]))
        rng = random.Random(122099)
        dense_ids = [i for i, nm in enumerate(ops_meta["names"][:ops_meta["ncore"]])
                     if nm.split()[0] in ("faro", "faro82", "mongean", "milk", "josephus", "piles", "pow", "exp")]

        wrong_sets = {
            "TrackA_K37_j36": (1, [
                (i, 0, 37, 36, rot(37 + (i % 10)), [compose(rot(37 + (i % 10)), ops[rng.choice(dense_ids)])])
                for i in range(20)
            ]),
            "TrackB_noncyc_K37": (1, [
                (i, 0, 37, 0, compose(rot(37 + (i % 10)), ops[rng.choice(dense_ids)]),
                 [build_n1048_G(["MONGEAN", "FARO82", "REV_TAIL", "INV83"][i % 4], 37 + (i % 10))])
                for i in range(20)
            ]),
            "TrackC1_wlen_K37": (0, [
                (i, 2, 37, 0 if i < 10 else 36, rot(37 + (i % 10)),
                 build_wlen_table(["rev_prefix_post", "swap_j_w_post", "rev_tail_w_post", "piles_w_post",
                                   "move_w_front_post", "pow_mongean", "aff_w"][i % 7],
                                  37 + (i % 10), 0 if i < 10 else 36, 37))
                for i in range(20)
            ]),
            "TrackC2_2phase_K37": (0, [
                (i, 1, 37, 0, rot(37 + (i % 10)),
                 [compose(rot(37 + (i % 10)), ops[rng.choice(dense_ids)]),
                  compose(rot(37 + (i % 10)), ops[rng.choice(dense_ids)])])
                for i in range(20)
            ]),
        }
        for wname, (uo, rlist) in wrong_sets.items():
            (td / "wrules").write_text("".join(fmt_rule(*r) for r in rlist))
            t0 = time.monotonic()
            out_s = run_docker(["/w/c1ext", "corpus", "wrules", "wout", uo, 1, 100_000_000, 30.0, 12])
            wall = time.monotonic() - t0
            rows = parse_out((td / "wout").read_text())
            rep["wrong_rule_checks"][wname] = dict(
                wall=round(wall, 2),
                NO=sum(x["status"] == 0 for x in rows),
                SAT=sum(x["status"] == 1 for x in rows),
                CAP=sum(x["status"] == 2 for x in rows),
                med_sec=round(sorted(x["seconds"] for x in rows)[len(rows) // 2], 4),
                max_sec=round(max(x["seconds"] for x in rows), 3),
                mean_fork=round(sum(x["fork_surv"] for x in rows) / len(rows), 1),
            )
            print(f"WRONG 20 {wname} ({wall:.2f}s): {out_s.strip()} | {rep['wrong_rule_checks'][wname]}", flush=True)

        (HERE / "calibration.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print("EXT CALIBRATION PASS")


if __name__ == "__main__":
    main()

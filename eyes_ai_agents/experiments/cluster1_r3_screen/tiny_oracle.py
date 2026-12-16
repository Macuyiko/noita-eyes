"""Tiny exhaustive oracle for c1scan.cpp soundness (zero false negatives / zero false positives).

Constructs miniature corpora (still over N=83 with short sequences: op=2, pw=2,
pe=2, h5=5, w1s_off=1, gap=1, w1s=6 with 1-cell overlap, tailW=0, tailE=0) so
Python can exhaustively enumerate ALL binary flag words and test physical deck
existence directly, then compare 1-to-1 against c1scan.cpp on both positive and
negative rules!
"""
import hashlib
import json
import os
import random
import subprocess
import tempfile
from pathlib import Path

from calibrate import HERE, IMAGE, N, build_n1048_G, dec_panel, enc_panel, parse_results, rot, sha


def fmt_mini(op, pw, pe, h5w, h5e, w1s_off, gap, w1sb):
    parts = [
        [len(op), *op],
        [len(pw), *pw],
        [len(pe), *pe],
        [len(h5w), *h5w],
        [len(h5e), *h5e],
        [w1s_off],
        [len(gap), *gap],
        [len(w1sb), *w1sb],
        [0],
        [0],
    ]
    return "\n".join(" ".join(map(str, r)) for r in parts) + "\n"


def brute_exists_p2(op, pw, pe, h5w, h5e, w1s_off, gap, w1sb, K, s, B):
    """Exhaustively enumerate ALL binary flag combinations (op, pw, pe, h5, gap)
    and check whether ANY physical 83-card raw-1 deck P0 satisfies them."""
    A = rot(s)
    I = list(range(N))

    def mul(a, b):
        return [a[b[i]] for i in range(N)]

    def inv(a):
        r = [0] * N
        for i, v in enumerate(a):
            r[v] = i
        return r

    U = [A, B]
    w1s_a = h5w[w1s_off:] + gap + w1sb[:len(w1sb) - (len(h5w) - w1s_off + len(gap))]
    h5_edges = list(set(zip(h5w, h5e)))
    w1s_edges = list(set(zip(w1s_a, w1sb)))

    # Enumerate (mw, me, mh5, mgap) = 2^(2+2+5+1) = 1024; and op flags = 2^2 = 4 -> 4096 total!
    # For each, collect per-card allowed slots in raw-1 deck P0 + edge constraints, then solve!
    ALL = (1 << N) - 1
    ORD = ((1 << K) - 1) ^ 1

    def img_m(f, mask):
        out = 0
        m = mask
        while m:
            b = m & -m
            m ^= b
            out |= 1 << f[b.bit_length() - 1]
        return out

    active = sorted(set(op + pw + pe + h5w + h5e + gap + w1sb))
    for mop in range(1 << len(op)):
        fop = I[:]
        dom_op = {c: ALL for c in active}
        ok = True
        for i, c in enumerate(op):
            z = (mop >> i) & 1
            dom_op[c] &= (1 << fop[0]) if z else img_m(fop, ORD)
            if not dom_op[c]:
                ok = False
                break
            fop = mul(fop, U[z])
        if not ok:
            continue
        for mw in range(1 << len(pw)):
            fw = fop[:]
            dom_w = dict(dom_op)
            ok = True
            for i, c in enumerate(pw):
                z = (mw >> i) & 1
                dom_w[c] &= (1 << fw[0]) if z else img_m(fw, ORD)
                if not dom_w[c]:
                    ok = False
                    break
                fw = mul(fw, U[z])
            if not ok:
                continue
            for me in range(1 << len(pe)):
                if pw[0] != pe[0] and (mw & me & 1):
                    continue
                fe = fop[:]
                dom_e = dict(dom_w)
                ok = True
                for i, c in enumerate(pe):
                    z = (me >> i) & 1
                    dom_e[c] &= (1 << fe[0]) if z else img_m(fe, ORD)
                    if not dom_e[c]:
                        ok = False
                        break
                    fe = mul(fe, U[z])
                if not ok:
                    continue
                h5_map = mul(fe, inv(fw))
                for mh5 in range(1 << len(h5w)):
                    fw2, fe2 = fw[:], fe[:]
                    dom_h = dict(dom_e)
                    ok = True
                    f33 = None
                    for t in range(len(h5w)):
                        if t == w1s_off:
                            f33 = fw2[:]
                        z = (mh5 >> t) & 1
                        dom_h[h5w[t]] &= (1 << fw2[0]) if z else img_m(fw2, ORD)
                        dom_h[h5e[t]] &= (1 << fe2[0]) if z else img_m(fe2, ORD)
                        if not dom_h[h5w[t]] or not dom_h[h5e[t]]:
                            ok = False
                            break
                        fw2 = mul(fw2, U[z])
                        fe2 = mul(fe2, U[z])
                    if not ok:
                        continue
                    for mgap in range(1 << len(gap)):
                        fw3 = fw2[:]
                        dom_g = dict(dom_h)
                        ok = True
                        for g, c in enumerate(gap):
                            z = (mgap >> g) & 1
                            dom_g[c] &= (1 << fw3[0]) if z else img_m(fw3, ORD)
                            if not dom_g[c]:
                                ok = False
                                break
                            fw3 = mul(fw3, U[z])
                        if not ok:
                            continue
                        h_w1 = mul(fw3, inv(f33))
                        # Check if a global injection P0^-1 exists on active satisfying dom_g + h5_edges + w1s_edges
                        adj = {c: [] for c in active}
                        ih5, iw1 = inv(h5_map), inv(h_w1)
                        for x, y in h5_edges:
                            adj[x].append((y, h5_map))
                            adj[y].append((x, ih5))
                        for x, y in w1s_edges:
                            adj[x].append((y, h_w1))
                            adj[y].append((x, iw1))
                        # Build components
                        seen = set()
                        comps = []
                        bad = False
                        for root in active:
                            if root in seen:
                                continue
                            vs = [root]
                            pos = {root: I[:]}
                            seen.add(root)
                            idx = 0
                            ok_s = dom_g[root]
                            while idx < len(vs) and ok_s:
                                u = vs[idx]; idx += 1
                                for v, mp in adj[u]:
                                    if v not in pos:
                                        seen.add(v); vs.append(v); pos[v] = mul(mp, pos[u])
                                    else:
                                        new_ok = 0
                                        m = ok_s
                                        while m:
                                            b = m & -m; m ^= b; s0 = b.bit_length() - 1
                                            if pos[v][s0] == mp[pos[u][s0]]:
                                                new_ok |= b
                                        ok_s = new_ok
                            opts = []
                            m = ok_s
                            while m:
                                b = m & -m; m ^= b; s0 = b.bit_length() - 1
                                occ = 0; good = True
                                for v in vs:
                                    p = pos[v][s0]
                                    if not (dom_g[v] & (1 << p)) or (occ & (1 << p)):
                                        good = False; break
                                    occ |= 1 << p
                                if good:
                                    opts.append((s0, occ))
                            if not opts:
                                bad = True; break
                            comps.append(opts)
                        if bad:
                            continue
                        comps.sort(key=len)

                        def pack(k, taken):
                            if k == len(comps):
                                return True
                            for _, occ in comps[k]:
                                if not (taken & occ) and pack(k + 1, taken | occ):
                                    return True
                            return False

                        if pack(0, 0):
                            return True
    return False


def main():
    rng = random.Random(121777)
    rules = [
        (37, 37, build_n1048_G("MONGEAN", 37)),
        (27, 31, build_n1048_G("INV83", 31)),
        (10, 17, build_n1048_G("FARO82", 17)),
        (5, 11, build_n1048_G("REV_TAIL", 11)),
    ]
    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1scan.cpp").write_bytes((HERE / "c1scan.cpp").read_bytes())

        def run_docker(args):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=4", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=120,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "c1scan.cpp", "-o", "c1scan"])
        checked = sat_cnt = no_cnt = 0
        # 24 miniature instances: 12 planted positives + 12 mismatched (negatives/mixed)
        for idx in range(24):
            K, s, B = rules[idx % len(rules)]
            K_use = 4 if idx >= 12 else 6  # tight K so negatives actually occur!
            deck = rng.sample(range(N), N)
            draw = lambda n: [0 if rng.random() < 0.25 else rng.randrange(1, K_use) for _ in range(n)]
            op = draw(2); pw = draw(2); pe = draw(2)
            while pw[0] == pe[0]:
                pe[0] = rng.randrange(1, K_use)
            h5 = draw(5); gap = draw(1)
            w1s_p = h5[1:] + gap
            w1sb_h = w1s_p + w1s_p[:1]
            w1_ct = enc_panel(deck, op + pw + h5 + gap + w1sb_h, s, B)
            e2_ct = enc_panel(deck, op + pe + h5, s, B)
            # Test with true rule on first 12, and a DIFFERENT rule on next 12
            tK, ts, tB = (K_use, s, B) if idx < 12 else (K_use, rules[(idx + 1) % len(rules)][1], rules[(idx + 1) % len(rules)][2])
            (td / "mini").write_text(fmt_mini(w1_ct[:2], w1_ct[2:4], e2_ct[2:4],
                                              w1_ct[4:9], e2_ct[4:9], 1, w1_ct[9:10], w1_ct[10:16]))
            (td / "rule").write_text(f"0 {tK} {ts} " + " ".join(map(str, tB)) + "\n")
            run_docker(["/w/c1scan", "mini", "rule", "out", 2, 1, 0, 50_000_000, 30.0, 1])
            row = parse_results((td / "out").read_text())[0]
            assert row["status"] in (0, 1), row
            oracle = brute_exists_p2(w1_ct[:2], w1_ct[2:4], e2_ct[2:4],
                                     w1_ct[4:9], e2_ct[4:9], 1, w1_ct[9:10], w1_ct[10:16], tK, ts, tB)
            assert (row["status"] == 1) == oracle, (idx, row["status"], oracle)
            if row["status"] == 1:
                okW, hsW = dec_panel(row["init_deck"], w1_ct, tK, ts, tB)
                okE, hsE = dec_panel(row["init_deck"], e2_ct, tK, ts, tB)
                assert okW and okE and hsW[:2] == hsE[:2] and hsW[4:9] == hsE[4:9] and hsW[5:11] == hsW[10:16]
                sat_cnt += 1
            else:
                no_cnt += 1
            checked += 1
        assert sat_cnt >= 12 and no_cnt >= 6, (sat_cnt, no_cnt)
        print(f"TINY ORACLE PASS: {checked} instances ({sat_cnt} SAT, {no_cnt} NO), 100% agreement")


if __name__ == "__main__":
    main()

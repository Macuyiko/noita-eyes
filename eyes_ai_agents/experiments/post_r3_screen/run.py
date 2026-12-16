"""Post-R3 multi-paradigm generative + structural discriminator screen (8 mechanisms x 16 seeds).

No Eyes key fitting. Uses continuous English prose (with mixed-case + punctuation
from raw Grimm for K=63 models) planted with the Eyes' exact panel lengths, opening
tree, E1/W1 and E4/E5 differing bursts, Cluster-1 H5/W1S/H1 repeats, and Cluster-2
E4/W4/E5 N1132 3-vs-4-vs-3 junction. Every single run verifies 100% exact decryption.
"""
import hashlib
import json
import random
import re
import statistics
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS_PATH = ROOT / "data/corpus.json"
GRIMM_PATH = ROOT / "experiments/english_grimm_source/raw_2591.txt"

NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = {"E1": 99, "W1": 103, "E2": 118, "W2": 102, "E3": 137, "W3": 124, "E4": 119, "W4": 120, "E5": 114}
N = 83

ALPHA37 = " abcdefghijklmnopqrstuvwxyz0123456789"
C37 = {c: i for i, c in enumerate(ALPHA37)}
# 63-char mixed-case + digits + space + basic punctuation
ALPHA63 = " abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ01234567.,!"
assert len(ALPHA63) == 64
ALPHA63 = ALPHA63[:63]
C63 = {c: i for i, c in enumerate(ALPHA63)}

POOL_SIZES = {c: 2 for c in ALPHA37}
POOL_SIZES[" "] = 4
for _c in "etaoins":
    POOL_SIZES[_c] = 3
assert sum(POOL_SIZES.values()) == 83


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rot(s: int) -> list[int]:
    return [(i + s) % N for i in range(N)]


def comp(a: list[int], b: list[int]) -> list[int]:
    return [a[b[i]] for i in range(N)]


def inv(p: list[int]) -> list[int]:
    r = [0] * N
    for i, v in enumerate(p): r[v] = i
    return r


def rand_perm(rng: random.Random) -> list[int]:
    p = list(range(N)); rng.shuffle(p); return p


def rand_trig_perm(rng: random.Random, forbid: set[int], K: int) -> list[int]:
    """Random perm G with G[:K] disjoint from forbid."""
    ok = [v for v in range(N) if v not in forbid]
    rng.shuffle(ok)
    front = ok[:K]
    rest = [v for v in range(N) if v not in set(front)]
    rng.shuffle(rest)
    return front + rest


def load_prose() -> tuple[str, str]:
    raw = GRIMM_PATH.read_text(encoding="utf-8-sig")
    body = re.split(r"(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$", raw)[1]
    t37 = " ".join(re.findall(r"[a-z0-9]+", body.lower()))
    # Mixed-case + basic punctuation mapped to ALPHA63
    cleaned = re.sub(r"\s+", " ", body).strip()
    t63 = "".join(ch for ch in cleaned if ch in C63)
    return t37, t63


def build_planted_bodies(seed: int, prose: str, cmap: dict[str, int]) -> dict[str, list[int]]:
    """Build 9 planted bodies with Eyes lengths, opening tree, E1/W1 & E4/E5 bursts,
    Cluster-1 H5 + W1S + H1, and Cluster-2 E4/W4/E5 N1132 3-vs-4-vs-3 junction."""
    rng = random.Random(seed)
    SP = cmap[" "]

    def take(n: int) -> list[int]:
        o = prose.index(" ", rng.randrange(len(prose) // 10, len(prose) * 8 // 10)) + 1
        return [cmap[c] for c in prose[o:o + n]]

    def enc_str(s: str) -> list[int]:
        return [cmap[c] for c in s]

    bodies = {nm: take(LENGTHS[nm] - 1) for nm in NAMES}
    # Opening tree
    c02 = take(2)
    grp_a = c02 + take(22)
    grp_a[23] = SP
    for nm in ("E1", "W1", "E2"):
        bodies[nm][:24] = grp_a[:]
    # E1/W1 bursts (4-char diff, 4-char match, 4-char diff, 13-char match)
    bodies["E1"][24:28] = enc_str("gold")
    bodies["W1"][24:28] = enc_str("west")
    bodies["E1"][28:32] = bodies["W1"][28:32] = enc_str(" in ")
    bodies["E1"][32:36] = enc_str("dark")
    bodies["W1"][32:36] = enc_str("blue")
    shared13 = [SP] + take(12)
    bodies["E1"][36:49] = bodies["W1"][36:49] = shared13[:]
    while bodies["E2"][24] in (bodies["E1"][24], bodies["W1"][24]):
        bodies["E2"][24] = cmap["a"] + rng.randrange(26)

    # Group B openings
    grp_b = c02 + take(3)
    while grp_b[2] == grp_a[2]:
        grp_b[2] = cmap["a"] + rng.randrange(26)
    for nm in ("W2", "E3", "W3", "E4", "W4", "E5"):
        bodies[nm][:5] = grp_b[:]
    grp_b2 = grp_b + take(4)
    for nm in ("E3", "E4", "W4", "E5"):
        bodies[nm][:9] = grp_b2[:]
    grp_b3 = grp_b2 + take(11)
    grp_b3[19] = SP
    for nm in ("E4", "W4", "E5"):
        bodies[nm][:20] = grp_b3[:]

    # E4/E5 re-sync bursts at body [20:42)
    bodies["E4"][20:24] = enc_str("wind")
    bodies["E5"][20:24] = enc_str("salt")
    bodies["E4"][24:27] = bodies["E5"][24:27] = enc_str(" at")
    bodies["E4"][27] = cmap["s"]; bodies["E5"][27] = cmap["m"]
    bodies["E4"][28:31] = bodies["E5"][28:31] = enc_str(" in")
    bodies["E4"][31:34] = enc_str("old"); bodies["E5"][31:34] = enc_str("new")
    bodies["E4"][34] = bodies["E5"][34] = SP
    bodies["E4"][35:37] = enc_str("up"); bodies["E5"][35:37] = enc_str("to")
    bodies["E4"][37:40] = bodies["E5"][37:40] = enc_str(" an")

    # Cluster 1: H5 (W1[29:57) == E2[34:62)), W1S (W1[34:60) == W1[64:90)), H1 (E2[39:63) == E2[74:98))
    # (Body indices = raw - 1)
    bodies["E2"][33:61] = bodies["W1"][28:56][:]
    bodies["W1"][63:89] = bodies["W1"][33:59][:]
    bodies["E2"][73:97] = bodies["E2"][38:62][:]

    # Cluster 2: W4[34:67) == E5[33:66), E4[46:65) == W4[48:67) == E5[47:66),
    # then N1132 3-vs-4-vs-3 variable slot with differing word boundaries:
    #   E4[65:68) = "a b" (body 64:67), E5[66:69) = "cat" (body 65:68), W4[67:71) = "four" (body 66:70)
    # then shared right passage E4[68:101) == E5[69:102) == W4[71:104) (length 30..33)!
    left33 = [SP] + take(31) + [SP]
    bodies["W4"][33:66] = left33[:]
    bodies["E5"][32:65] = left33[:]
    bodies["E4"][45:64] = left33[14:33][:]  # body 45..63 = raw 46..64
    bodies["E4"][64:67] = enc_str("a b")    # raw 65..67 (has space!)
    bodies["E5"][65:68] = enc_str("cat")    # raw 66..68 (no space!)
    bodies["W4"][66:70] = enc_str("four")   # raw 67..70 (len 4!)
    right33 = [SP] + take(32)
    bodies["E4"][67:100] = right33[:]       # raw 68..100
    bodies["E5"][68:98] = right33[:30]      # raw 69..98
    bodies["W4"][70:103] = right33[:]       # raw 71..103
    return bodies


# ---------- Metrics ----------

def check_bijection(a: list[int], b: list[int]) -> tuple[bool, int, int, dict]:
    f, r = {}, {}
    for x, y in zip(a, b):
        if x == y:
            return False, 0, 0, {}
        if f.get(x, y) != y or r.get(y, x) != x:
            return False, 0, 0, {}
        f[x] = y; r[y] = x
    return True, len(f), len(a) - len(f), f


def evaluate_corpus(ct_bodies: dict[str, list[int]]) -> dict:
    all_v = [x for nm in NAMES for x in ct_bodies[nm]]
    distinct = len(set(all_v))
    # Sliding 34-cell IC
    ics = []
    for nm in NAMES:
        s = ct_bodies[nm]
        for i in range(len(s) - 33):
            w = s[i:i + 34]
            c = Counter(w)
            ics.append(sum(v * (v - 1) for v in c.values()) / (34 * 33))
    mean_ic34 = sum(ics) / len(ics)
    # Lags 1..4
    lags = [sum(1 for nm in NAMES for i in range(len(ct_bodies[nm]) - L)
                if ct_bodies[nm][i] == ct_bodies[nm][i + L]) for L in range(1, 5)]
    # Exact re-syncs on planted windows (body coords: raw - 1)
    e1w1_4 = (ct_bodies["E1"][28:32] == ct_bodies["W1"][28:32])
    e1w1_13 = (ct_bodies["E1"][36:49] == ct_bodies["W1"][36:49])
    e4e5_3a = (ct_bodies["E4"][24:27] == ct_bodies["E5"][24:27])
    e4e5_3b = (ct_bodies["E4"][28:31] == ct_bodies["E5"][28:31])
    e4e5_3c = (ct_bodies["E4"][37:40] == ct_bodies["E5"][37:40])
    resync_cells = 4 * e1w1_4 + 13 * e1w1_13 + 3 * e4e5_3a + 3 * e4e5_3b + 3 * e4e5_3c
    # Planted isomorphs (body coords)
    h5_ok, _, h5_R, m_h5 = check_bijection(ct_bodies["W1"][28:56], ct_bodies["E2"][33:61])
    w1s_ok, _, w1s_R, _ = check_bijection(ct_bodies["W1"][33:59], ct_bodies["W1"][63:89])
    h1_ok, _, h1_R, _ = check_bijection(ct_bodies["E2"][38:62], ct_bodies["E2"][73:97])
    h3_ok, _, h3_R, m_h3 = check_bijection(ct_bodies["E4"][67:100], ct_bodies["W4"][70:103])
    # N1132 E4/E5 partner retention across raw [65:68) (body [45:64) vs [67:97))
    k1_ok, _, _, k1 = check_bijection(ct_bodies["E4"][45:64], ct_bodies["E5"][46:65])
    k3_ok, _, _, k3 = check_bijection(ct_bodies["E4"][67:97], ct_bodies["E5"][68:98])
    shared_k = set(k1) & set(k3) if (k1_ok and k3_ok) else set()
    e4e5_kept_frac = (sum(k1[x] == k3[x] for x in shared_k) / len(shared_k)) if shared_k else None
    # Non-commutation check between H3 and H5 (if both valid)
    noncomm = False
    if h5_ok and h3_ok:
        for x in m_h5:
            if x in m_h3 and m_h5[x] in m_h3 and m_h3[x] in m_h5:
                if m_h3[m_h5[x]] != m_h5[m_h3[x]]:
                    noncomm = True; break
    return dict(distinct=distinct, ic34=mean_ic34, lags=lags, e1w1_13=e1w1_13,
                resync_cells=resync_cells, h5_ok=h5_ok, w1s_ok=w1s_ok, h1_ok=h1_ok, h3_ok=h3_ok,
                e4e5_kept_frac=e4e5_kept_frac, noncomm=noncomm)


# ---------- 8 Mechanisms (each verified 100% uniquely reversible) ----------

def make_pools(rng: random.Random):
    syms = list(range(N)); rng.shuffle(syms)
    pools, owner = [], [-1] * N
    pos = 0
    for cid, ch in enumerate(ALPHA37):
        sz = POOL_SIZES[ch]
        pl = syms[pos:pos + sz]; pools.append(pl)
        for u in pl: owner[u] = cid
        pos += sz
    return pools, owner


def enc_dec_m1_r1_parity(bodies, rng):
    p0 = rand_perm(rng); g0 = rand_perm(rng); g1 = rand_perm(rng)
    while comp(g0, g1) == comp(g1, g0): g1 = rand_perm(rng)
    pools, owner = make_pools(rng)
    out = {}
    for nm, pt in bodies.items():
        P = p0[:]; wp = 0; prev = -1; ct = []
        for p in pt:
            pl = pools[p]; idx = wp % len(pl); c = P[pl[idx]]
            if c == prev: c = P[pl[(idx + 1) % len(pl)]]
            ct.append(c); prev = c
            if p == 0: P = comp(P, g0 if wp % 2 == 0 else g1); wp = 0
            else: wp += 1
        # Decode check
        Pd = p0[:]; wd = 0; dec = []
        for c in ct:
            p = owner[Pd.index(c)]; dec.append(p)
            if p == 0: Pd = comp(Pd, g0 if wd % 2 == 0 else g1); wd = 0
            else: wd += 1
        assert dec == pt
        out[nm] = ct
    return out


def enc_dec_m2_r1_rot(bodies, rng):
    p0 = rand_perm(rng); A = rot(37); G = rand_perm(rng)
    pools, owner = make_pools(rng)
    out = {}
    for nm, pt in bodies.items():
        P = p0[:]; wp = 0; prev = -1; ct = []
        for p in pt:
            pl = pools[p]; idx = wp % len(pl); c = P[pl[idx]]
            if c == prev: c = P[pl[(idx + 1) % len(pl)]]
            ct.append(c); prev = c
            P = comp(P, G if p == 0 else A)
            wp = 0 if p == 0 else wp + 1
        Pd = p0[:]; dec = []
        for c in ct:
            p = owner[Pd.index(c)]; dec.append(p)
            Pd = comp(Pd, G if p == 0 else A)
        assert dec == pt
        out[nm] = ct
    return out


def enc_dec_omit_prev(bodies, rng, K: int, s: int):
    p0 = rand_perm(rng); A = rot(s); G = rand_perm(rng)
    out = {}
    for nm, pt in bodies.items():
        P = p0[:]; prev = -1; ct = []
        for p in pt:
            q = P.index(prev) if prev >= 0 else N
            sl = p if p < q else p + 1
            c = P[sl]; assert c != prev
            ct.append(c); prev = c
            P = comp(P, G if p == 0 else A)
        Pd = p0[:]; prevd = -1; dec = []
        for c in ct:
            q = Pd.index(prevd) if prevd >= 0 else N
            sl = Pd.index(c); assert sl != q
            p = sl if sl < q else sl - 1
            assert 0 <= p < K
            dec.append(p); prevd = c
            Pd = comp(Pd, G if p == 0 else A)
        assert dec == pt
        out[nm] = ct
    return out


def enc_dec_two_trig(bodies, rng, t2: int):
    K = 37; A = rot(37); p0 = rand_perm(rng)
    G1 = rand_trig_perm(rng, {0, t2}, K)
    G2 = rand_trig_perm(rng, {0, t2}, K)
    out = {}
    for nm, pt in bodies.items():
        P = p0[:]; ct = []
        for p in pt:
            ct.append(P[p])
            P = comp(P, G1 if p == 0 else (G2 if p == t2 else A))
        Pd = p0[:]; dec = []
        for c in ct:
            p = Pd.index(c); assert p < K; dec.append(p)
            Pd = comp(Pd, G1 if p == 0 else (G2 if p == t2 else A))
        assert dec == pt
        out[nm] = ct
    return out


def enc_dec_rot_swap_last(bodies, rng, s: int):
    """P <- P o swap(p, 82) o R_s  (wait: emit P[p], swap slot p with slot 82 so emitted card moves
    to 82, then rotate by s so slot 82 lands at (82-s)%83; for structural no-double require (82-s)%83 >= K!)."""
    K = 37; p0 = rand_perm(rng); A = rot(s)
    # Wait: if new[i] = old[A[i]], card at old slot 82 moves to new slot (82 - s) % 83.
    # For s=37: (82-37)%83 = 45 >= 37! For s=1: (82-1)%83 = 81 >= 37! Both guarantee lag1 == 0!
    assert (82 - s) % N >= K
    out = {}
    for nm, pt in bodies.items():
        P = p0[:]; ct = []
        for p in pt:
            ct.append(P[p])
            P[p], P[82] = P[82], P[p]
            P = [P[i] for i in A]
        Pd = p0[:]; dec = []
        for c in ct:
            p = Pd.index(c); assert p < K; dec.append(p)
            Pd[p], Pd[82] = Pd[82], Pd[p]
            Pd = [Pd[i] for i in A]
        assert dec == pt
        out[nm] = ct
    return out


def main():
    raw_c = CORPUS_PATH.read_bytes()
    actual = {nm: seq[1:] for nm, seq in json.loads(raw_c)["full"].items()}
    act_m = evaluate_corpus(actual)
    print(f"ACTUAL EYES: distinct={act_m['distinct']} IC34={act_m['ic34']:.5f} lags={act_m['lags']} "
          f"resync={act_m['resync_cells']} H5/W1S/H1/H3={act_m['h5_ok']}/{act_m['w1s_ok']}/{act_m['h1_ok']}/{act_m['h3_ok']} "
          f"E4E5_kept={act_m['e4e5_kept_frac']:.2f}", flush=True)

    t37, t63 = load_prose()
    bodies37 = [build_planted_bodies(124000 + i, t37, C37) for i in range(16)]
    bodies63 = [build_planted_bodies(124100 + i, t63, C63) for i in range(16)]

    models = [
        ("M1_R1_HOMO83_PARITY",   bodies37, lambda b, r: enc_dec_m1_r1_parity(b, r)),
        ("M2_R1_HOMO83_ROT37",    bodies37, lambda b, r: enc_dec_m2_r1_rot(b, r)),
        ("M3_OMIT_PREV_S1_K37",   bodies37, lambda b, r: enc_dec_omit_prev(b, r, 37, 1)),
        ("M4_OMIT_PREV_S37_K63",  bodies63, lambda b, r: enc_dec_omit_prev(b, r, 63, 37)),
        ("M5_OMIT_PREV_S1_K63",   bodies63, lambda b, r: enc_dec_omit_prev(b, r, 63, 1)),
        ("M6a_TWO_TRIG_RARE_W",   bodies37, lambda b, r: enc_dec_two_trig(b, r, C37["w"])),
        ("M6b_TWO_TRIG_MED_R",    bodies37, lambda b, r: enc_dec_two_trig(b, r, C37["r"])),
        ("M7_ROT37_SWAP_LAST",    bodies37, lambda b, r: enc_dec_rot_swap_last(b, r, 37)),
        ("M8_ROT1_SWAP_LAST",     bodies37, lambda b, r: enc_dec_rot_swap_last(b, r, 1)),
    ]

    summary = {"hashes": {"corpus.json": sha(raw_c), "run.py": sha(Path(__file__).read_bytes()),
                          "PLAN.md": sha((HERE / "PLAN.md").read_bytes())},
               "actual": act_m, "models": {}}

    for mname, bset, fn in models:
        ms = []
        for i, b in enumerate(bset):
            ct = fn(b, random.Random(124500 + 100 * len(summary["models"]) + i))
            m = evaluate_corpus(ct)
            assert m["lags"][0] == 0, (mname, i, m["lags"])
            ms.append(m)
        kept_vals = [m["e4e5_kept_frac"] for m in ms if m["e4e5_kept_frac"] is not None]
        rec = dict(
            distinct_83=sum(m["distinct"] == 83 for m in ms),
            mean_ic34=round(statistics.mean(m["ic34"] for m in ms), 5),
            med_lags=[int(statistics.median(m["lags"][k] for m in ms)) for k in range(4)],
            lag2_lt_lag3=sum(m["lags"][1] < m["lags"][2] for m in ms),
            e1w1_13_exact=sum(m["e1w1_13"] for m in ms),
            med_resync=int(statistics.median(m["resync_cells"] for m in ms)),
            h5_valid=sum(m["h5_ok"] for m in ms),
            w1s_valid=sum(m["w1s_ok"] for m in ms),
            h1_valid=sum(m["h1_ok"] for m in ms),
            h3_valid=sum(m["h3_ok"] for m in ms),
            med_e4e5_kept=round(statistics.median(kept_vals), 3) if kept_vals else None,
            n_e4e5_valid=len(kept_vals),
        )
        gate_pass = (
            0.0095 <= rec["mean_ic34"] <= 0.0145
            and (rec["e1w1_13_exact"] >= 10 or rec["med_resync"] >= 20)
            and rec["h5_valid"] >= 8 and rec["h3_valid"] >= 8
            and (rec["med_e4e5_kept"] is not None and rec["med_e4e5_kept"] <= 0.50)
        )
        rec["gate_pass"] = gate_pass
        summary["models"][mname] = rec
        print(f"{mname:22s} | IC34={rec['mean_ic34']:.5f} lags={str(rec['med_lags']):14s} L2<L3={rec['lag2_lt_lag3']:2d}/16 "
              f"| resync13={rec['e1w1_13_exact']:2d}/16 med={rec['med_resync']:2d} "
              f"| H5/W1S/H1/H3={rec['h5_valid']:2d}/{rec['w1s_valid']:2d}/{rec['h1_valid']:2d}/{rec['h3_valid']:2d} "
              f"| E4E5kept={str(rec['med_e4e5_kept']):5s} | PASS={gate_pass}", flush=True)

    (HERE / "result.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("POST-R3 SCREEN DONE")


if __name__ == "__main__":
    main()

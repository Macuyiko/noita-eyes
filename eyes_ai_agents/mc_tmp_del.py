"""
mc_unknown_b_and_openings.py
1. Inspects exact openings pos[0..35) of all 9 panels, especially pos 20, pos 22, pos 24, pos 38 matches.
2. Runs Monte Carlo statistical discriminator of:
   - Plain R3 with UNKNOWN RANDOM B in S_83 (s in {1, 29, 35, 41}, K=27)
   - OMIT_PREV R3 with UNKNOWN RANDOM B in S_83 (K=27, 45, 63)
   - Pure BPE-83 / K=83 R3 with random B
   against real Eyes corpus statistics (overall lag 1..6, Solo W2/E3/W3 lag 1..4 vs Cluster1+2 lag 1..4,
   overall IC, sliding IC20, unique symbols).
"""
import numpy as np
from eyes import load_corpus

corp = load_corpus()
names = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
print("=== OPENINGS pos 0..34 ===")
print("pos: " + " ".join(f"{i:2d}" for i in range(35)))
for n in names:
    v = corp[n]
    print(f"{n:3s}: " + " ".join(f"{v[i]:2d}" for i in range(35)))

print("\n=== POS 20..25 COMPARISON ACROSS ALL 9 PANELS ===")
for t in range(18, 28):
    vals = {n: corp[n][t] for n in names}
    print(f"pos {t:2d}: " + " ".join(f"{n}={vals[n]:2d}" for n in names))

# Real Eyes corpus stats
def corpus_stats(seqs):
    # seqs: dict name -> array (header-inclusive, pos 1..end is body)
    all_lag = {d: [0, 0] for d in range(1, 7)}
    solo_lag = {d: [0, 0] for d in range(1, 7)}
    clus_lag = {d: [0, 0] for d in range(1, 7)}
    ic_num = 0; ic_den = 0
    ic20s = []
    for n, v in seqs.items():
        b = v[1:]
        L = len(b)
        cnt = np.bincount(b, minlength=83)
        ic_num += int(np.sum(cnt * (cnt - 1)))
        ic_den += L * (L - 1)
        for i in range(0, L - 20 + 1, 5):
            w = b[i:i+20]
            wc = np.bincount(w, minlength=83)
            ic20s.append(float(np.sum(wc * (wc - 1))) / (20 * 19))
        target = solo_lag if n in ("W2", "E3", "W3") else clus_lag
        for d in range(1, 7):
            eq = int(np.sum(b[:-d] == b[d:]))
            tot = L - d
            all_lag[d][0] += eq; all_lag[d][1] += tot
            target[d][0] += eq; target[d][1] += tot
    return {
        "lag": {d: (all_lag[d][0], all_lag[d][1]) for d in range(1, 7)},
        "solo_lag": {d: (solo_lag[d][0], solo_lag[d][1]) for d in range(1, 7)},
        "clus_lag": {d: (clus_lag[d][0], clus_lag[d][1]) for d in range(1, 7)},
        "ic": ic_num / ic_den,
        "ic20": float(np.mean(ic20s)),
    }

real = corpus_stats({n: np.array(corp[n], dtype=np.int32) for n in names})
print("\n=== REAL EYES CORPUS STATS ===")
print(f"IC={real['ic']:.5f} (rand={1/83:.5f}) IC20={real['ic20']:.5f}")
for d in range(1, 7):
    a, b = real["lag"][d]; sa, sb = real["solo_lag"][d]; ca, cb = real["clus_lag"][d]
    print(f"  lag {d}: ALL {a:2d}/{b} ({a/(b/83):.2f}x) | SOLO {sa:2d}/{sb} ({sa/(sb/83):.2f}x) | CLUS {ca:2d}/{cb} ({ca/(cb/83):.2f}x)")

# English-like letter distribution + prose spacing
# Zipf-like weights for K-1 letters (space freq ~ 18%)
rng = np.random.default_rng(2026)
eng26 = np.array([8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.1,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.07])
eng26 /= eng26.sum()

def gen_prose(L, K, rng):
    if K == 27:
        probs = eng26
    else:
        # Zipf over K-1 symbols
        w = 1.0 / (np.arange(1, K) ** 0.85)
        probs = w / w.sum()
    out = np.empty(L, dtype=np.int32)
    out[0] = 0
    wlen = 0; target = int(rng.integers(2, 8))
    for i in range(1, L):
        if wlen >= target:
            out[i] = 0; wlen = 0; target = int(rng.integers(2, 8))
        else:
            out[i] = 1 + int(rng.choice(K - 1, p=probs))
            wlen += 1
    return out

def sim_model(mode, K, s, n_trials=200):
    lens = [len(corp[n]) for n in names]
    R_s = np.array([(i + s) % 83 for i in range(83)], dtype=np.int32)
    lag1s, lag2s, lag3s, lag4s, ics = [], [], [], [], []
    zero_l1 = 0
    for tr in range(n_trials):
        P0 = rng.permutation(83).astype(np.int32)
        # Random B with B^-1[0] >= K (required for lag 1 = 0 at space->letter? Actually test unconstrained random B!)
        B = rng.permutation(83).astype(np.int32)
        seqs = {}
        for idx, n in enumerate(names):
            pt = gen_prose(lens[idx], K, rng)
            P = P0.copy()
            ct = np.empty(lens[idx], dtype=np.int32); ct[0] = 0
            if mode == "PLAIN":
                for t in range(1, lens[idx]):
                    p = pt[t]
                    ct[t] = P[p]
                    P = P[B] if p == 0 else P[R_s]
            elif mode == "PLAIN_SAFE_B":
                # Ensure B[1..K-1] does not hit 0 (so space followed by letter never repeats space!)
                while np.any(B[1:K] == 0):
                    B = rng.permutation(83).astype(np.int32)
                for t in range(1, lens[idx]):
                    p = pt[t]
                    ct[t] = P[p]
                    P = P[B] if p == 0 else P[R_s]
            elif mode == "OMIT_PREV":
                prev = -1
                for t in range(1, lens[idx]):
                    p = pt[t]
                    # map p in 0..K-1 onto 82 slots skipping prev
                    slot = p if (prev < 0 or p < prev) else (p + 1)
                    if slot >= 83: slot -= 83
                    ct[t] = P[slot]
                    prev = int(np.where(P == ct[t])[0][0])  # relative index in next P
                    P = P[B] if p == 0 else P[R_s]
                    prev = int(np.where(P == ct[t])[0][0])
            seqs[n] = ct
        st = corpus_stats(seqs)
        lag1s.append(st["lag"][1][0])
        lag2s.append(st["lag"][2][0])
        lag3s.append(st["lag"][3][0])
        lag4s.append(st["lag"][4][0])
        ics.append(st["ic"])
        if st["lag"][1][0] == 0: zero_l1 += 1
    print(f"{mode:14s} K={K:2d} s={s:2d}: lag1={np.mean(lag1s):5.2f} (P(0)={zero_l1/n_trials:.2f}) | lag2={np.mean(lag2s):5.2f} (real=5) | lag3={np.mean(lag3s):5.2f} (real=10) | lag4={np.mean(lag4s):5.2f} (real=17) | IC={np.mean(ics):.5f} (real={real['ic']:.5f})")

print("\n=== MONTE CARLO: UNKNOWN RANDOM B IN S_83 ===")
for s in (1, 17, 29, 35, 41):
    sim_model("PLAIN", 27, s, n_trials=120)
for s in (29, 35, 41):
    sim_model("PLAIN_SAFE_B", 27, s, n_trials=120)
for K in (27, 45, 63):
    sim_model("OMIT_PREV", K, 1, n_trials=80)
for K in (45, 63):
    sim_model("OMIT_PREV", K, 35, n_trials=80)

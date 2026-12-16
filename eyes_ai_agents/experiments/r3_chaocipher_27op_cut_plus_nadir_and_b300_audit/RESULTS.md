# `N1814` — First-Ever `903,953`-Rule Uniform `27`-op Chaocipher (`U(p) = R^p o N`, Zero Space/Letter Split) Exact `lag2=5`/`lag3=9`/`lag1=0` Census & Universal Fixed-Destination-Slot Stutter-Endpoint Theorem (All $83!$ Uniform $U(p) = R^p \circ N$ Excluded Under Any Stutter Resync!)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
  - Direct corpus check: `1,027` body cells have `lag1 = 0`, **`lag2 = 5`**, **`lag3 = 9`**; synchronized stutter endpoints have unequal ciphertext symbols `W1/E1[28] = (52, 63)`, `W1/E1[36] = (20, 26)`, `E4/E5[24] = (1, 44)`, `E4/E5[28] = (4, 59)`.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, **Uniform `27`-op Single-Wheel Chaocipher** $P_{t+1} = P_t \circ R^{p_t} \circ N$ for ALL $p_t \in [0..26]$ (**ZERO Space-vs-Letter split, ZERO `no_adj`, ZERO `max_wlen`!**): read $c_t = P_t[p_t]$, rotate $p_t \to 0$ (`R^{p_t}`), apply fixed permutation $N \in S_{83}$, so $c_t$ deterministically lands at singleton slot $s^* = N^{-1}(0)$.
- **Four Exhaustive Families (`903,953` rules, ZERO `CAP`s):**
  1. `AGL(1, 83)` Chaocipher (`6,806` rules, containing all `83` Pure Cut-at-Used-Card $N = R^a$; also `100%` universally excluded under Cluster-1 by `N1768`/`N1772`).
  2. `BYRNE_MOVE` Nadir-Shift Chaocipher: ALL $83 \times 82 \times 83 = 564,898$ rules $N = \text{Move}(j_{\text{src}} \to j_{\text{dst}}) \circ R^a$.
  3. `BYRNE_SWAP` Swap-Nadir Chaocipher: ALL $\binom{83}{2} \times 83 = 282,449$ rules $N = \text{Swap}(j_1, j_2) \circ R^a$.
  4. `B300` Chaocipher: ALL $300 \times 83 \times 2 = 49,800$ rules $B \circ R^a$ and $R^a \circ B$.
- **Three Strictly Separated Model-Conditional Tiers:**
  - **Tier 1A (Pure Corpus `lag2=5` & `lag3=9` — ZERO `lag1=0`, ZERO prose/Space/isomorph/stutter assumptions):** Requires $\exists p_1 \in [0..26]$ with $N^{-1}((s^* - p_1)\bmod 83) \in [0..26]$ AND $\exists p_1, p_2 \in [0..26]$ with $N^{-1}((N^{-1}((s^* - p_1)\bmod 83) - p_2)\bmod 83) \in [0..26]$.
  - **Tier 1B (+ Structural `lag1=0` Zero-Repeat $s^* \in [27..82]$):** Still zero prose/Space/isomorph/stutter assumptions.
  - **Tier 2 (Universal Fixed-Destination-Slot Stutter-Endpoint Theorem — model-conditional ONLY on exact deck resync $P_{t+1}^{(1)} = P_{t+1}^{(2)}$ at ANY of the 4 stutter endpoints):** Since $P_{t+1}[s^*] = c_t$ for ALL $p \in [0..K-1]$, emitting $c_t^{(1)} \neq c_t^{(2)}$ forces $P_{t+1}^{(1)}[s^*] \neq P_{t+1}^{(2)}[s^*]$, algebraically excluding **ALL $83!$** uniform fixed-destination-slot rules $U(p) = R^p \circ N$ for any $K$ and any $P_0 \in S_{83}$!

## Mandatory Direct Planted Calibrations (`4/4` PASS)
1. `CALIB1 BYRNE_1_41_a30`: `sim(l1=0, l2=143, l3=10, pin=True)` vs `exact=(1, 1, 1, 1)` (PASS)
2. `CALIB2 PURE_CUTAT_a15`: `sim(l1=0, l2=0, l3=143, pin=True)` vs `exact=(1, 0, 1, 0)` (PASS)
3. `CALIB3 CHAO_MONGEAN_a0`: `sim(l1=0, l2=33, l3=42, pin=True)` vs `exact=(1, 1, 1, 1)` (PASS)
4. `CALIB4 STUTTER_END_PIN`: `20/20` random $N \in S_{83}$ verify $P_{t+1}[s^*] = c_t$ for all `27` $p \in [0..26]$ (PASS)

## Exact Results (`3.86s`, ZERO `CAP`s)

| Family | Total Rules | Tier 1A (`lag2&3`) Excl. | `% T1A` | Tier 1B (`+zr lag1`) Excl. | `% T1B` | Tier 1B Survivors | Tier 2 (Any Stutter Resync) |
|---|---:|---:|---:|---:|---:|---:|---|
| `PURE_CUTAT_83` (sub `AGL`) | 83 | 32 | 38.55% | 59 | 71.08% | 24 | **100.00%** (also `N1768`) |
| `AGL(1,83)_CHAO_6806` | 6,806 | 52 | 0.76% | 2,266 | 33.29% | 4,540 | **100.00%** (also `N1768`) |
| `BYRNE_MOVE_564898` | 564,898 | **184,124** | **32.59%** | **367,886** | **65.12%** | 197,012 | **100.00%** |
| `BYRNE_SWAP_282449` | 282,449 | **82,336** | **29.15%** | **174,217** | **61.68%** | 108,232 | **100.00%** |
| `B300_CHAO_49800` | 49,800 | **2,317** | **4.65%** | **18,517** | **37.18%** | 31,283 | **100.00%** |
| **Grand Total (`903,953`)** | **903,953** | **268,829** | **29.74%** | **562,886** | **62.27%** | **341,067** | **100.00% (all $83!$)** |

## Scope & Revisit Condition
- **Excluded without stutter/isomorph/prose assumptions:** `268,829 / 903,953 (29.74%)` by pure corpus `lag2=5 & lag3=9` alone (Tier 1A), rising to `562,886 / 903,953 (62.27%)` with structural `lag1=0` (Tier 1B).
- **Excluded under any synchronized stutter resync (Tier 2):** `100.00%` of all $83!$ uniform fixed-destination-slot Chaocipher rules $U(p) = R^p \circ N$.
- **Revisit:** Reopen the `341,067` Tier 1B zero-stutter survivors with a pairwise-difference / non-smearing Cluster-1 solver, or test 2-wheel Chaocipher (coupled plaintext+ciphertext wheels) or Space-triggered Chaocipher (`U_L(p) = R^p o N`, `U_{sp} = B`).

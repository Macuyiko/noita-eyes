# N2308 — Catalog-Free (`All 83! B`) Lag-1..10 Spectral Discovery & Exact Arbitrary-$P_0$ Search of the Untested Small-Alphabet Window ($K = 20..25, S = 20..26$)

## Motivation & Catalog-Free Spectral Discovery

1. **Catalog-Free (`All 83! B`) Lag-1..10 Spectral Audit:**
   For *any* 2-class right-action GAK with ordinary shift $A = \text{rot}(S)$, contiguous active set $P = [0..K-1]$, and **any arbitrary unknown $B \in S_{83}$** (all $83! = 3.9 \times 10^{124}$ permutations), a lag-$d$ repeat $c_i = c_{i+d}$ with zero $B$-triggers in $[i, i+d)$ requires $p_i - p_{i+d} \equiv d \cdot S \pmod{83}$, which is impossible whenever $(d \cdot S) \bmod 83 \in [K, 83 - K]$.
   - Computing exact layout-averaged lag-1..6 multipliers across all $S \in [27..41]$ ($K \ge 27$) shows **no contiguous stride $S \in [27..41]$ matches the observed corpus lag-1..6 curve** (`[0.00x, 0.41x, 0.75x, 2.18x, 0.93x, 1.02x]`, literal-deduplicated `[0.00x, 0.46x, 0.75x, 1.99x, 1.05x, 1.16x]`):
     - $S \in [27..35]$ suppresses lag-4 (`0.15x..0.63x`) and spikes lag-3 or lag-5 (`1.5x..2.35x`).
     - $S \in [37..41]$ and `ROT1_STR2` spike lag-2 (`1.65x..2.52x` vs `0.41x` observed).
   - **Unique Surviving Contiguous Window:** **$K \in [20..23], S \in [20..23]$**, centered on **$S = 21$** ($4 \cdot 21 = 84 \equiv +1 \pmod{83}$), yields catalog-free lag-1..6 multipliers `[0.00*, 0.36, 0.58, 2.00, 0.67..0.86, 0.74]` — matching **native Finnish prose** (`20` native letters excluding foreign loan letters `B,C,F,G,Q,W,X,Z,Å` + space = `21`) and **Classical Latin prose** (`20–21` letters + space = `21–22`).
2. **Zero Prior Coverage:** Auditing all `2,315` entries of `ledger.csv` confirmed `0` prior 2-class GAK tests in $K \in [19..25], S \in [20..26]$.

## Exact Model, Mega-Catalog, Controls & Inputs

- **Corpus:** `data/corpus.json` (`sha256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals `[start:end)`.
- **Script:** `experiments/small_k_finnish_latin_lag4_exact.py` (`sha256` recorded in `small_k_finnish_latin_lag4_exact.json`).
- **Combined Mega-Catalog (`41,066` unique non-`AGL(1,83)` permutations):**
  - `direct_B` (`6,420` unique): `CLASSIC_FULL` (`2,657`: Faro Out/In + inverses + powers, cut-reverses, half/quarter reverses, 2/3-block cut-swaps, columnar, rail-fence) + `PRNG_NOITA` (`3,763`: Park-Miller `16807` fwd/bwd, Python MT19937, C `msvcrt` across `0..1000` + 80 Noita keywords).
  - `relative_tau` (`34,646` unique, $B = A \circ \tau$): ALL `29,506` partial $\tau$s from `N2305` (`POP_INS 6,474`, `SUB_REV 3,320`, `SUB_ROT 6,974`, `BLOCK_SWAP 1,039`, `PART_FARO 1,743`, `K_SWAPS 3,320`, `CYCLES3 6,636`) + `5,140` `LARGE_PARTIAL` $\tau$s ($k = 43..81$).
- **Exact Coupled 3-Stage Arbitrary-$P_0$ Solver:** Iterative-deepening 128-bit bitmask DFS with singleton-exclusion (`us_lo/us_hi`), coupled `W1[34:90] + E2[39:98] + E4[68:101] + E5[33:66]`, backward `W1[1:34]`, and direct coupled $P_0 = D_1$ verification across `E4[1:35] + W2[1:30] + E3[1:30] + W3[1:30]`.
- **Mandatory Controls (`10/10 PASS`):** Planted arbitrary-$P_0$ controls across `K = 20..25, S = 20..26`, `space` (`max_wlen = 12`), `ZFREE` (`max_wlen = inf, no_adj = False`), `PRE-STEP`, interior `t_slot = 10`, `Faro`, `PRNG_NOITA`, `POP_INS`, `SUB_REV`, and `LARGE_PARTIAL` all passed (`res = 2`, `0` false exclusions).

## Results (`899,688` Rules, `1,006.06s`)

| Config | Mode | Cat | $(K, S, t_{\text{slot}})$ Count | Timing | Total | Exact `NO` | `% NO` | Coupled S3 `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `P1_DIRECT_K20_25_ALL28KS` | space | direct | 27 | POST | 173,340 | 41,827 | 24.1% | **0** | 131,513 | 338.9s |
| `P2_DIRECT_K20_22_ZFREE` | zfree | direct | 6 | POST | 38,520 | 17,223 | 44.7% | **0** | 21,297 | 31.7s |
| `P3_DIRECT_K20_22_PRESTEP` | space | direct | 6 | PRE | 38,520 | 11,063 | 28.7% | **0** | 27,457 | 70.2s |
| `P4_DIRECT_K21_INTERIOR` | space | direct | 4 | POST | 25,680 | 6,497 | 25.3% | **0** | 19,183 | 47.1s |
| `P5_TAU_K20_25_SPACE12KS` | space | tau | 12 | POST | 415,752 | 280,034 | 67.4% | **0** | 135,718 | 389.6s |
| `P6_TAU_K21_ZFREE_AND_PRE` | zfree | tau | 3 | POST | 103,938 | 66,083 | 63.6% | **0** | 37,855 | 17.3s |
| `P7_TAU_K21_PRESTEP` | space | tau | 3 | PRE | 103,938 | 88,472 | 85.1% | **0** | 15,466 | 85.9s |
| **TOTAL** | | | **61** | | **899,688** | **511,199** | **56.82%** | **0** | **388,489** | **1,006.1s** |

## Key Findings & Honest Scope Limits

1. **Zero Hits Across All `899,688` Rules:** Every single config (`P1..P7`) returned **`0` coupled Stage-3 hits**, with **`511,199` (`56.82%`)** formally excluded for every $P_0 \in S_{83}$ and every language under the stated alignments.
2. **Honest Scope Limits:** All `388,489` `CAP` entries are strictly `UNKNOWN`, not exclusions. Non-catalog arbitrary $B \in S_{83}$, scattered active sets $P$, dense multi-slot trigger classes (`|T| >= 4, no_adj = False`), and non-2-class mechanisms remain open.

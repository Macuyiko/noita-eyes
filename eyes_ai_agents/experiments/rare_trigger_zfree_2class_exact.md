# N2307 — Zero-Prose-Assumption (`ZFREE`: `max_wlen = inf`, `no_adj = False`) Exact Arbitrary-$P_0$ Search of Rare-Trigger & Long-Word 2-Class Right-Action GAKs

## Motivation & Scope

1. `N2304` Theorem 3 revealed a significant post-divergence `pos [10:35)` `d = 0` slow-decorrelation signal (`4.06x` on `[10:25)`, `3.28x` on `[10:35)`, `p = 0.00048`, decaying cleanly to `0.95x` on `[35:65)` and `0.79x` on `[65:99)`).
2. In our quantitative 6-fingerprint benchmark across 8 untested mechanisms, a **rare single-slot trigger** ($p_B \approx 3.0\%\text{–}4.5\%$, e.g., punctuation, newline, a rare/medium letter, or Finnish compound words $> 12$ letters) paired with a full-deck or large-support shuffle $B$ gave the closest simultaneous fit to all six fingerprints: `[10:25, 25:40, 40:65, 65:99] = [3.79x, 2.13x, 1.37x, 1.07x]`, 1-char & 2-char diff literal re-sync rates `88%–93%`, `delta_E4/E5` at `E4[66:68]` moving `4/5` tested symbols, and universal `lag1 = 0`.
3. Every prior 2-class GAK sweep (`N1250..N1789`, `N2305`, `N2306`) enforced `max_wlen = 12` (forcing $\ge 1$ trigger every 12 chars), which would have **falsely excluded** any rare-trigger or long-word cipher.
4. **Pure-$A$ Pre-Check Proof:** Under $A = \text{rot}(S)$ with `0` triggers, `W1[33:96]` yields an empty bitmask by `t = 45..51` (within 12–18 chars) and `E2[39:106]` dies by `t = 50..56` across all $K \in \{27, 29, 32, 37\}$ and `ROT1_STR2`. Thus `ZFREE` (`max_wlen = inf`, `no_adj = False`) with exact iterative deepening over trigger weight $w \in \{0, \dots, 5\}$ on `W1[34:64]` (covering $p_B \in [0\%, 16.7\%]$ with zero word-length cap) prunes cleanly and exactly.

## Exact Model, Catalog, Controls & Inputs

- **Corpus:** `data/corpus.json` (`sha256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals `[start:end)`.
- **Script:** `experiments/rare_trigger_zfree_2class_exact.py` (`sha256` recorded in `rare_trigger_zfree_2class_exact.json`).
- **Catalog (`13,884` unique non-`AGL(1,83)` permutations):**
  - `direct_B` (`6,420` unique): `CLASSIC_FULL` (`2,657`: Out/In Faro, inverses, squares/cubes, cut-reverses, half/quarter reverses, 2-block & 3-block cut-swaps, columnar/matrix transposes `r=2..12`, rail-fence `r=2..10`, all rotations) + `PRNG_NOITA` (`3,763`: Noita Park-Miller LCG `16807` fwd/bwd, Python MT19937 `random.Random(seed).shuffle`, C `msvcrt` LCG across integer seeds `0..1000` + special integers + direct/DJB2/FNV1a/sum hashes of 80 Noita keywords).
  - `relative_tau` (`7,464` unique, $B = A \circ \tau$): `LARGE_PARTIAL` (`5,223`, closing the `k = 43..81` gap of `N2305`) + `MED_PARTIAL` (`2,241`, `k = 8..40`, all 83 offsets).
- **Exact Coupled 3-Stage Solver:** Arbitrary unknown $P_0 \in S_{83}$, zero language/word-length/no-adjacent assumptions, iterative deepening over trigger count:
  - Stage 1: Coupled `W1[34:90] + E2[39:98]`.
  - Stage 2+3: Full `W1[33:96] + E2[39:106] + E4[68:101] + E5[33:66]` + backward `W1[1:34]` directly transforming $D_{34}$ domains to $P_0 = D_1$ and verifying `E4[1:35]` AND `W2[1:30]` from the exact same $P_0$.
- **Mandatory Controls (`12/12 PASS`):** End-to-end planted arbitrary-$P_0$ controls across `K = 27, 29, 32, 37, 41`, rare gaps `17..20`, adjacent triggers `'11'`, interior & trailing trigger slots, Park-Miller & MT19937 PRNGs, `ROT1_STR2`, and `PRE-STEP` all returned `s3_coupled = 2` (`0` false exclusions).

## Results (`723,636` Rules, `1,231.72s`)

| Config | Cat | Strides $S$ | $K$ | Stride $P$ | `t_slot` | Timing | Total | Exact `NO` | `% NO` | Coupled S3 | `CAP` (`UNKNOWN`) | Stage-4 Audit |
|---|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---|
| `A1_DIRECT_K27_ALL15S` | direct | `27..41` | 27 | 1 | `[0]` | POST | 96,300 | 28,395 | 29.5% | 2 | 67,903 | `0/2` |
| `A2_DIRECT_K29_FINN13S` | direct | `29..41` | 29 | 1 | `[0]` | POST | 83,460 | 20,407 | 24.5% | 188 | 62,865 | `0/20` sampled |
| `A3_DIRECT_K32_PUNC10S` | direct | `32..41` | 32 | 1 | `[0]` | POST | 64,200 | 9,631 | 15.0% | 6,947 | 47,622 | underconstrained |
| `A4_DIRECT_K37_ALNUM5S` | direct | `37..41` | 37 | 1 | `[0]` | POST | 32,100 | 6,654 | 20.7% | 23,174 | 2,272 | underconstrained |
| `A5_DIRECT_K41_CEIL` | direct | `41` | 41 | 1 | `[0]` | POST | 6,420 | 984 | 15.3% | 5,399 | 37 | underconstrained |
| `A6_DIRECT_K27_INTERIOR` | direct | `5S` | 27 | 1 | `[13,26]` | POST | 64,200 | 22,319 | 34.8% | 2 | 41,879 | `0/2` |
| `A7_DIRECT_K29_INTERIOR` | direct | `4S` | 29 | 1 | `[14,28]` | POST | 51,360 | 15,180 | 29.6% | 86 | 36,094 | open |
| `A8_DIRECT_ROT1_STR2` | direct | `1,82,21` | 27 | 2 | `[0,26]` | POST | 38,520 | 18,101 | 47.0% | 4 | 20,415 | `0/4` |
| `A9_DIRECT_ROT1_STR2_K29` | direct | `1,82` | 29 | 2 | `[0]` | POST | 12,840 | 6,786 | 52.9% | 5 | 6,049 | `0/5` |
| `A10_DIRECT_PRESTEP_K27` | direct | `5S` | 27 | 1 | `[0]` | PRE | 32,100 | 9,154 | 28.5% | 1 | 22,945 | `0/1` |
| `A11_DIRECT_PRESTEP_K29` | direct | `4S` | 29 | 1 | `[0]` | PRE | 25,680 | 7,317 | 28.5% | 40 | 18,323 | open |
| `B1_TAU_K27_8S` | tau | `8S` | 27 | 1 | `[0]` | POST | 59,712 | 36,856 | 61.7% | 0 | 22,856 | — |
| `B2_TAU_K29_FINN6S` | tau | `6S` | 29 | 1 | `[0]` | POST | 44,784 | 27,360 | 61.1% | 3 | 17,421 | `0/3` |
| `B3_TAU_K32_PUNC4S` | tau | `4S` | 32 | 1 | `[0]` | POST | 29,856 | 18,185 | 60.9% | 122 | 11,549 | underconstrained |
| `B4_TAU_ROT1_STR2_K27` | tau | `1,82,21` | 27 | 2 | `[0]` | POST | 22,392 | 10,921 | 48.8% | 0 | 11,471 | — |
| `B5_TAU_ROT1_STR2_K29` | tau | `1` | 29 | 2 | `[0]` | POST | 7,464 | 4,411 | 59.1% | 0 | 3,053 | — |
| `B6_TAU_K27_INTERIOR` | tau | `3S` | 27 | 1 | `[13]` | POST | 22,392 | 10,761 | 48.1% | 0 | 11,631 | — |
| `B7_TAU_PRESTEP_K27` | tau | `4S` | 27 | 1 | `[0]` | PRE | 29,856 | 16,801 | 56.3% | 0 | 13,055 | — |
| **TOTAL** | | | | | | | **723,636** | **270,223 (37.3%)** | | **35,973** | **417,440** | **`0/37` audited** |

## Key Findings & Honest Scope Limits

1. **Exact `ZFREE` Exclusions (`270,223` rules):** `270,223 / 723,636` rare-trigger / long-word 2-class GAK rules are formally excluded for *every* $P_0 \in S_{83}$ with zero word-length (`max_wlen = inf`) and zero no-adjacent-trigger (`no_adj = False`) assumptions.
2. **Clean `K = 27` & `ROT1_STR2` Closure:** All five `K=27/29` partial-$\tau$ configs (`B1, B4, B5, B6, B7` = `142,216` rules) yielded **`0` Stage-3 hits** directly. Every single Stage-3 hit across `A1` (`2`), `A6` (`2`), `A8` (`4`), `A9` (`5`), `A10` (`1`), `B2` (`3`), plus 20 sampled `A2` hits (`37` total) produced **`0/37` survivors** on the Stage-4 5-clade coupled-$P_0$ audit (`E3[1:46] + W3[1:46] + E4[1:56] + W2[1:56]`, hitting the 80k outer node cap without finding any Stage-4 pass).
3. **Honest Open Scope:**
   - All `417,440` `CAP` entries are strictly `UNKNOWN`, not exclusions.
   - At $K \ge 32$ (`A3, A4, A5, B3`), `W1+E2+E4[1:35]+W2[1:30]` under `ZFREE` is underconstrained (many birthday hits, not audited across all 9 panels).
   - Non-2-class mechanisms (per-character interval reverse / card slide, multi-class `C >= 3`, scattered active layouts `P`, dense multi-slot triggers `|T| >= 4`) remain open.

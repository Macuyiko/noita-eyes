# N2306 — Exact Arbitrary-$P_0$ Search of Strided-Layout $\text{rot}(1)$, PRE-STEP, and Multi-Slot Trigger Partial-Perturbation 2-Class GAKs

## Motivation & Scope

`N2305` closed contiguous active layouts $[0..K-1]$ ($K \in \{27, 29, 32\}$) under post-step single-slot triggers (`A = rot(S)`, $B = A \circ \tau$) across `29,506` partial perturbations $\tau$. Three major untested structural blind spots remained within partial-perturbation 2-class GAKs:

1. **Part 1 (`P1_STRIDED` — Small-Stride $A = \text{rot}(1), \text{rot}(2), \text{rot}(3..13), \text{rot}(21), \text{rot}(82)$ with Strided Active Layouts):**
   Under $A = \text{rot}(1)$ (or $\text{rot}(82)$), placing the active alphabet on even slots $P = \{0, 2, 4, \dots, 2(K-1)\}$ (stride 2) or $P = \{0, 3, 6, \dots, 3(K-1)\}$ (stride 3) guarantees **universal lag-1 no-doubles** ($P \cap (P + S \bmod 83) = \emptyset$) for any $K \le 41$ (stride 2) or $K \le 27$ (stride 3), while yielding exact local-shift deck evolution rather than large-jump shifts $S \in [27..41]$.
2. **Part 2 (`P2_PRESTEP` — Update-Before-Emit / PRE-STEP Timing):**
   In `PRE-STEP`, the state updates *before* emitting $c_t$:
   $$D_{t+1} = D_t \circ G(p_t), \qquad c_t = D_{t+1}[p_t],$$
   shifting the alignment of trigger events relative to emitted symbols across Cluster 1+2 and backward `W1[1:33]` replay.
3. **Part 3 (`P3_MULTIDELIM` — Multi-Slot Delimiter Trigger Sets $|P_{\text{trig}}| \in \{2, 3\}$):**
   Instead of a single trigger slot (`0`), two or three distinct plaintext slots (e.g., space + punctuation/newline, with `no_adj = True`) trigger $B = A \circ \tau$.

## Exact Model, Controls & Inputs

- **Corpus:** `data/corpus.json` (`sha256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals `[start:end)`.
- **Script:** `experiments/strided_prestep_multitrig_exact.py` (`sha256: 3838e518f15f996838440517e02e97f6b1189aed2f1b4b0c6cfa29a8cc0828c3`).
- **Perturbation Catalog:** Exact same `29,506` unique bijective $\tau$s across 7 families (`POP_INS`, `SUB_REV`, `SUB_ROT`, `BLOCK_SWAP`, `PART_FARO`, `K_SWAPS`, and all `6,636` 3-cycles `(0, a, b)`), all 83 offsets.
- **Exact Solver:** 128-bit bitmask-propagation DFS over arbitrary unknown initial deck $P_0 \in S_{83}$ (zero language assumption, `max_wlen = 12`).
  - Stage 1: Weak-tie-bounded Cluster-1 (`W1[34:90] + E2[39:98]`) coupled $f_{30}, f_{35}, f_5$ equations.
  - Stage 2: Full `W1[33:96] + E2[39:106]`, alignment-free backward `W1[1:33]` replay, plus coupled Cluster-2 `E4[68:101]` and `E5[33:66]`.
  - Stage 3 (follow-up exact common-$P_0$ verifier): Simultaneous common-$P_0$ compatibility across `W1[1:103] + E1[33:37] + E4[1:21]` on all saved Stage-2 `SAT` hits.
- **Mandatory Controls (`10/10 PASS`):** Planted arbitrary-$P_0$ controls across `P1_ROT1_STR2_K27`, `P1_ROT1_STR2_K29`, `P1_ROT1_STR3_K27`, `P1_ROT21_STR2_K29`, `P1_ROT82_STR2_K27`, `P2_PRE_K27_S31`, `P2_PRE_K29_S41`, `P2_PRE_ROT1_STR2`, `P3_DELIM2_K27`, and `P3_DELIM3_K27` all recovered `SAT` (`0` false exclusions).
  - *Calibration note:* `|P_trig| >= 2` with `no_adj = False` (dense multi-slot triggers such as vowels) failed calibration in DFS because removing the `no_adj` constraint prevents singleton pinning on `t=0..29`; it was deliberately omitted from DFS and remains open for a SAT/CP-SAT solver.

## Results (`1,416,288` Rules, `1,210.41s`)

| Config | Part | Strides $S$ | $K$ | $|P_{\text{trig}}|$ | Timing | `no_adj` | Total | Exact `NO` | Stage-2 `SAT` | `CAP` (`UNKNOWN`) | Stage-3 Pass |
|---|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|
| `P1_ROT1_STR2_K27` | `P1_STRIDED` | `1` | 27 | 1 | POST | True | 29,506 | 25,803 | 0 | 3,703 | — |
| `P1_ROT1_STR2_K29` | `P1_STRIDED` | `1` | 29 | 1 | POST | True | 29,506 | 25,550 | 0 | 3,956 | — |
| `P1_ROT1_STR2_K32` | `P1_STRIDED` | `1` | 32 | 1 | POST | True | 29,506 | 24,723 | 0 | 4,783 | — |
| `P1_ROT1_STR2_K37` | `P1_STRIDED` | `1` | 37 | 1 | POST | True | 29,506 | 16,499 | 101 | 12,906 | `0/15` sampled |
| `P1_ROT1_STR2_K27_F` | `P1_STRIDED` | `1` | 27 | 1 | POST | False | 29,506 | 15,875 | 0 | 13,631 | — |
| `P1_ROT82_STR2_K27` | `P1_STRIDED` | `82` | 27 | 1 | POST | True | 29,506 | 23,256 | 0 | 6,250 | — |
| `P1_ROT82_STR2_K29` | `P1_STRIDED` | `82` | 29 | 1 | POST | True | 29,506 | 22,475 | 0 | 7,031 | — |
| `P1_ROT1_STR3_K27` | `P1_STRIDED` | `1` | 27 | 1 | POST | True | 29,506 | 19,085 | 0 | 10,421 | — |
| `P1_ROT2_STR3_K27` | `P1_STRIDED` | `2` | 27 | 1 | POST | True | 29,506 | 6,410 | 0 | 23,096 | — |
| `P1_ROT21_STR2_K27` | `P1_STRIDED` | `21` | 27 | 1 | POST | True | 29,506 | 26,076 | 0 | 3,430 | — |
| `P1_ROT21_STR2_K29` | `P1_STRIDED` | `21` | 29 | 1 | POST | True | 29,506 | 24,910 | 0 | 4,596 | — |
| `P1_ROT21_STR2_K32` | `P1_STRIDED` | `21` | 32 | 1 | POST | True | 29,506 | 15,157 | 2 | 14,347 | `0/2` |
| `P1_ODD_STR2_K27` | `P1_STRIDED` | `3,5,7,11,13` | 27 | 1 | POST | True | 147,530 | 66,353 | 0 | 81,177 | — |
| `P2_PRE_K27_10S` | `P2_PRESTEP` | `10 strides` | 27 | 1 | PRE | True | 295,060 | 268,836 | 0 | 26,224 | — |
| `P2_PRE_K29_7S` | `P2_PRESTEP` | `7 strides` | 29 | 1 | PRE | True | 206,542 | 188,031 | 0 | 18,511 | — |
| `P2_PRE_ROT1_STR2_27` | `P2_PRESTEP` | `1` | 27 | 1 | PRE | True | 29,506 | 25,717 | 0 | 3,789 | — |
| `P2_PRE_ROT1_STR2_29` | `P2_PRESTEP` | `1` | 29 | 1 | PRE | True | 29,506 | 25,452 | 0 | 4,054 | — |
| `P2_PRE_ROT21_STR2_27` | `P2_PRESTEP` | `21` | 27 | 1 | PRE | True | 29,506 | 25,980 | 0 | 3,526 | — |
| `P3_DELIM2_K27` | `P3_MULTIDELIM` | `28,31,33,40,41` | 27 | 2 | POST | True | 147,530 | 139,167 | 0 | 8,363 | — |
| `P3_DELIM3_K27` | `P3_MULTIDELIM` | `28,31,40,41` | 27 | 3 | POST | True | 118,024 | 113,637 | 0 | 4,387 | — |
| `P3_DELIM2_ROT1_S2` | `P3_MULTIDELIM` | `1` | 27 | 2 | POST | True | 29,506 | 24,446 | 1 | 5,059 | `0/1` |
| `P3_DELIM3_ROT1_S2` | `P3_MULTIDELIM` | `1` | 27 | 3 | POST | True | 29,506 | 23,135 | 3 | 6,368 | `0/3` |
| **TOTAL** | | | | | | | **1,416,288** | **1,146,573 (80.96%)** | **107** | **269,608** | **0/21 saved** |

## Key Findings & Scope Limits

1. **Exact Exclusions (`80.96%`):** `1,146,573 / 1,416,288` rules are formally refuted for *every* initial deck $P_0 \in S_{83}$ and *every* language under the stated layout, timing, and Cluster-1/2 alignments.
2. **PRE-STEP (`P2_PRESTEP`) Completely Clean:** Across all `590,120` PRE-STEP rules (`K=27, 29`, contiguous and strided `rot(1)/rot(21)`), **`534,016` (`90.5%`) are exact `NO`** and **`0` survived Stage 2**.
3. **Stage-3 Common-$P_0$ Elimination:** All saved Stage-2 `SAT` hits (`2/2` `P1_ROT21_STR2_K32`, `1/1` `P3_DELIM2_ROT1_S2`, `3/3` `P3_DELIM3_ROT1_S2`, and `15/15` sampled `P1_ROT1_STR2_K37`) failed exact common-$P_0$ replay (`STAGE3_P0_PASS = 0`).
4. **Honest Open Scope:**
   - All `269,608` `CAP` entries are strictly `UNKNOWN`, not exclusions.
   - Dense multi-slot trigger classes (`|P_trig| >= 2` with `no_adj = False`, e.g., vowels), non-regular / scattered active sets `P`, non-cyclic or affine-riffle $A$, PRNG-generated $B$ (e.g., Noita Park-Miller LCG Fisher-Yates), and $>2$-class GAKs remain open and are the explicit targets of follow-up experiments.

# Experiment Results: First-Ever Zero-Prose-Assumption (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0`) 2-Stage Exact Full-$p_t$ Closure of `26`-op Self-Organizing Decks via `W1S`-First Engine

**Ledger ID:** `N1822`
**Script:** `r3_zfree_nomaxwlen_26op_w1s_2stage_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).

## Breakthrough Architecture (`W1S`-First 2-Stage Exact Full-$p_t$ Engine)
- Starts directly at `W1[33]` (`W1_body[32]`, arbitrary unknown $P_{W1,33} \in S_{83}$): branches `30` steps `W1[33:63)` (pruned by `6` internal short-lag repeats at lags `3, 4, 5, 7, 9, 17`), immediately runs `33` zero-branching deterministic `W1S` steps `W1[63:96)` and `23` zero-branching deterministic `H5[5:]` steps `E2[39:62)` (from an independent arbitrary $P_{E2,39} \in S_{83}$!), branches `8` `gapE` steps, and runs `36` zero-branching deterministic `H6 + H1` steps `E2[70:106)`.
- Every Stage-1 leaf is audited by **Stage-2 Exact Backward-Forward Fixed-Point Propagation + MRV Full-$p_t$ Branching + Independent Physical $(P_{W1,33}, P_{E2,39}) \in S_{83}^2$ Replay Verification** across all `130` emissions and all 4 `W1S/H5/H6/H1` plaintext+bijection equalities.
- **Simultaneously drops ALL FOUR prior `26`-op caveats:**
  1. `no_adj = False` (`ZFREE`: arbitrary consecutive triggers `0, 0, 0` allowed!)
  2. `max_wlen = 0` (`NO_MAXWLEN`: arbitrarily long triggerless runs `> 12` allowed, including all-letters!)
  3. `E1`-AGNOSTIC (zero `E1` stutter assumptions!)
  4. **INDEPENDENT $P_0$** (zero `W1[1:25) == E2[1:25)` shared-prefix / shared-$P_0$ assumption!)

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`3/3` PASS w/ Verified Physical Deck Replay)

| Calibration | Planted Violation (`[0,0]` / 16-letter run) | Old Strict (`no_adj, max_wlen=12`) | New `W1S`-First 2-Stage Exact |
|---|---|---:|---|
| `CALIB1_ZFREE_MTF_EXACT` | `MTF(p) o R^28`, `MONGEAN_0` | `0` (rejected) | **`1` (`s2=1, sp_cnt=13`, VERIFIED!)** |
| `CALIB2_ZFREE_SWP0_EXACT` | `Swap(p,0) o R^35`, `MILK_FWD` | `0` (rejected) | **`1` (`s2=1, sp_cnt=13`, VERIFIED!)** |
| `CALIB3_ZFREE_OMIT_EXACT` | `OMIT_PREV Swap(p,0) o R^1`, `MONGEAN_0` | `0` (rejected) | **`1` (`s2=1, sp_cnt=11`, VERIFIED!)** |

## Exact Full-$p_t$ Results (`8,186.9s` total, `ZERO TRUE_SAT`, **`4,525,279`** Stage-2 Leaks Refuted!)

| Slice | Family (`@8M / 25k`) | Rules | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Leaks Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_26OP_4OPS_NA26` | `{MTF, Swap(p,0), Swap(p,26), Move(p->13)}` x `8s` x `NA26` | `832` | **`832`** | **`100.00%`** | `0` | **`0`** | `503,947` | `716.7s` |
| `P2_ZFREE_26OP_MTF_SWP0_B300` | `{MTF, Swap(p,0)}` x `4s` (`27,28,35,41`) x `B300` | `2,400` | **`2,400`** | **`100.00%`** | `0` | **`0`** | `3,836,461` | `6,940.6s` |
| `P3_ZFREE_26OP_NOSP_K26_NA26` | No-Space `K=26` `{MTF, Swap(p,0)}` x `5s` x `NA26` | `260` | **`260`** | **`100.00%`** | `0` | **`0`** | `88,447` | `117.1s` |
| `P4_ZFREE_26OP_OMIT_NA26` | Shift-Down `OMIT_PREV` `{MTF, Swap(p,0), Swap(p,26)}` x `5s` (`0,1,2,5,13`) x `NA26` | `390` | `385` | `98.72%` | `0` | `5` | `96,424` | `380.8s` |
| **GRAND TOTAL** | **All 4 `ZFREE + NO_MAXWLEN + IND-P0` `26`-op Slices** | **`3,882`** | **`3,877`** | **`99.8712%`** | **`0`** | **`5`** | **`4,525,279`** | **`8,186.9s`** |

## Scope & Revisit Condition
- Conditional strictly on the 4 Cluster-1 constant bijections (`W1S`, `H5[5:]`, `H6`, `H1`).
- **100.0000% zero-CAP exact full-$p_t$ closure** across `NA26` (`4` ops x `8` strides), `B300` (`MTF` + `Swap(p,0)` x `4` strides), and No-Space `K=26` (`NA26`), eliminating **100%** of all `859` Stage-1 coarse leaks (`4,525,279` Stage-2 leaves refuted, `0` `TRUE_SAT`!).
- The `5` `P4_OMIT_NA26` CAPs remain strictly `UNKNOWN`.

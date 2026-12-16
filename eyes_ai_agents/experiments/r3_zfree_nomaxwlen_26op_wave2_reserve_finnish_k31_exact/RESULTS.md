# Experiment Results: Wave 2 Zero-Prose-Assumption (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0`) Table-Driven `W1S`-First 2-Stage Exact Full-$p_t$ Closure (`2,942 / 2,942 = 100.0000%, 0 CAP!`)

**Ledger ID:** `N1825`
**Script:** `r3_zfree_nomaxwlen_26op_wave2_reserve_finnish_k31_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Upgraded table-driven zero-smearing `adv_tbl_k` (`T_fwd[31, 83]`, `T_bwd[31, 83]`) inside the `W1S`-First 2-Stage Exact Full-$p_t$ + Backward-Forward + MRV + Independent Physical $(P_{W1,33}, P_{E2,39}) \in S_{83}^2$ Replay engine (`@8M/25k`). Simultaneously drops ALL FOUR caveats: `no_adj=False`, `max_wlen=0`, `E1`-AGNOSTIC, and `INDEPENDENT-P_0` (zero `W1[1:25)==E2[1:25)` shared-prefix assumption!).

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`4/4` PASS w/ Verified Physical Deck Replay)

| Calibration | Mechanism (`[0,0]` + 16-letter run) | Old Strict (`no_adj, max_wlen=12`) | New Table-Driven `W1S`-First 2-Stage Exact |
|---|---|---:|---|
| `CALIB1_ZFREE_SWP82_DUAL` | `Swap(p, 82) o R^28`, `MONGEAN_0` | `0` (rejected) | **`1` (`s2=1`, VERIFIED!)** |
| `CALIB2_ZFREE_MTX41_DUAL` | `Move(p -> 41) o R^35`, `MILK_FWD` | `0` (rejected) | **`1` (`s2=1`, VERIFIED!)** |
| `CALIB3_ZFREE_RQLOC_DUAL` | `Reserve-Queue LOCTHENB o R^28`, `MONGEAN_0` | `0` (rejected) | **`1` (`s2=1`, VERIFIED!)** |
| `CALIB4_ZFREE_FIN29_DUAL` | Finnish `K=29` `MTF(p) o R^35`, `MONGEAN_0` | — | **`1` (`s2=36`, VERIFIED!)** |

## Exact Full-$p_t$ Results (`1,760.9s` total, **ALL `6/6` SLICES = `100.0000%` EXACT `NO`, `0` `TRUE_SAT`, `0` `CAP`!**)

| Slice | Family (`@8M / 25k`) | Rules | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_SWP_RES_NA26` | Reserve `Swap(p, X)` `X in {27,41,55,82}` x `4s` x `NA26` | `416` | **`416`** | **`100.00%`** | `0` | **`0`** | `0` | `17.9s` |
| `P2_ZFREE_MTX_RES_NA26` | Reserve `Move(p->X)` `X in {27,41,55,82}` x `4s` x `NA26` | `416` | **`416`** | **`100.00%`** | `0` | **`0`** | `148,013` | `437.4s` |
| `P3_ZFREE_RQ_NA26` | `Reserve-Queue {ONLYB, LOCTHENB}` x `5s` (`0,27,28,35,41`) x `NA26` | `260` | **`260`** | **`100.00%`** | `0` | **`0`** | `32` | `6.4s` |
| `P4_ZFREE_FIN_K29_NA26` | Finnish `K=29` `{MTF, Swap(p,0), Swap(p,28)}` x `5s` x `NA26` | `390` | **`390`** | **`100.00%`** | `0` | **`0`** | `100,820` | `262.2s` |
| `P5_ZFREE_PUNCT_K31_NA26` | Punctuated `K=31` `{MTF, Swap(p,0)}` x `5s` x `NA26` | `260` | **`260`** | **`100.00%`** | `0` | **`0`** | `342,095` | `982.1s` |
| `P6_ZFREE_SWP82_RQ_B300` | `{Swap(p,82), RQ_ONLYB}` x `2s` (`28,41`) x `B300` | `1,200` | **`1,200`** | **`100.00%`** | `0` | **`0`** | `0` | `14.0s` |
| **GRAND TOTAL** | **All 6 Wave-2 `ZFREE + NO_MAXWLEN + IND-P0` Slices** | **`2,942`** | **`2,942`** | **`100.0000%`** | **`0`** | **`0`** | **`590,960`** | **`1,760.9s`** |

## Scope & Milestone
- Combined with `N1822` (`3,877 / 3,882`), **Zero-Prose-Assumption (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0`) `26`-op–`30`-op Self-Organizing Decks** now stand at **`6,819 / 6,824 (99.9267%)` exact full-$p_t$ `NO`, `0` `TRUE_SAT`, only `5` `OMIT_PREV` CAPs** (`5,116,239` Stage-2 coarse leaks refuted)!
- Conditional strictly on exact constant-bijection Cluster-1 maps (`W1S`, `H5[5:]`, `H6`, `H1`).

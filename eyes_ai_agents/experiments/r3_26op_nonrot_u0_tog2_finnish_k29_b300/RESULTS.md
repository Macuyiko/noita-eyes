# `N1808` — Four Brand-New `26`-op / `28`-op Self-Organizing Deck Dimensions: Complete `B300` Internal `Swap(p, Y)` (`100.00%`), Non-Rotation `U_0` (`AGL` Deck-Reversal/Doubling + `NA26`), `M=2` Space-Toggled `MTF`/`Swap(p, 0)`, & Finnish `K=29` `MTF`/`Swap`

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` deterministic-replay solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5` + deterministic `W1S/H6/H1` bijection intersection + `ex_emit` + iterative `prop_singletons` + backtrack-safe `intersect_rhs`), upgraded to support arbitrary non-rotation post-step `U_0`, $M=2$ Space-toggled phase tracking across `H5/W1S/H6/H1`, and Finnish `K=29` (`ord=[1..28], sp={0}`), `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions, cap=`1,000,000` nodes/rule.
- **Falsifier:** Any `cSAT` (`status=1`) rule is printed immediately and independently audited.

## Direct Planted Arbitrary-$P_0$ Calibrations (`5/5` PASS)
1. `CALIB1 MTF_NONROT_REV` (`MTF(p) o AGL_82_56`, `MONGEAN_0`): `status=1` (PASS)
2. `CALIB2 SWAP0_NONROT_NA` (`Swap(p, 0) o zr_NA26`, `MILK_FWD`): `status=1` (PASS)
3. `CALIB3 MTF_TOG2_STRIDE` ($M=2$ Space-Toggled `MTF(p) o {R^28, R^41}`, `MONGEAN_0`): `status=1` (PASS)
4. `CALIB4 FINNISH_K29_MTF` (Finnish `K=29` using letters `27, 28`, `MTF(p) o R^30`, `MILK_FWD`): `status=1` (PASS)
5. `CALIB5 FINNISH_K29_SWP0` (Finnish `K=29` using letters `27, 28`, `Swap(p, 0) o R^30`, `MONGEAN_0`): `status=1` (PASS)

## Exact Results (`676.6s` total, `@cap=1M`, `ZERO` `cSAT`!)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | `cSAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_SWAP_INT_B300_COMP` | ALL `27` internal `Swap(p, Y)` $\times$ `5s` $\times$ `NEW80` (`10,800`) + `5` key `Y` $\times$ `5s` $\times$ `NC194` (`4,850`) | 15,650 | **15,650** | **100.00%** | **0** | **0** | 71.8s |
| `P2_26OP_NONROT64_NA26` | `{MTF, Swap(p,0), Swap(p,26), Move-to-Y13}` $\circ$ `NONROT64` (`53` zr `AGL` + `11` zr `NA26`) $\times$ `NA26` | 6,656 | 5,533 | 83.13% | **0** | 1,123 | 292.0s |
| `P3_26OP_TOG2_B300` | $M=2$ Space-Toggled `{MTF, Swap(p,0)}` (`4` `{s0,s1}` + `2` `{B, B^-1}`) $\times$ `B300` | 3,600 | 2,993 | 83.14% | **0** | 607 | 100.2s |
| `P4_26OP_FINNISH_K29_B300` | Finnish `K=29` (`ord=[1..28]`) `{MTF, Swap(p,0), Swap(p,28)}` $\times$ `5` zr strides $\times$ `B300` | 4,500 | 3,888 | 86.40% | **0** | 612 | 164.8s |
| **Grand Total** | **All 4 Slices (`ZERO` `cSAT`!)** | **30,406** | **28,064** | **92.2976%** | **0** | **2,342** | **676.6s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):** `28,064 / 30,406 (92.30%)` exact `NO`, `0` `cSAT`, highlighted by **`100.0000%` (`15,650 / 15,650`, `0` CAP)** on `B300` Internal `Swap(p, Y)` (combined with `N1806`: **ALL `25,090 / 25,090 = 100.0000%`** internal `Swap(p, Y)` rules across `B300` closed with `0` cSAT and `0` CAP!).
- **UNKNOWN (not excluded):** `2,342` rules in `P2..P4` that reached `cap=1M`.
- **Revisit:** Reopen the `2,342` CAPs at higher cap (`10M+`), or test `no_adj=False`, `K != 27/29`, or non-catalog arbitrary $B \in S_{83}$.

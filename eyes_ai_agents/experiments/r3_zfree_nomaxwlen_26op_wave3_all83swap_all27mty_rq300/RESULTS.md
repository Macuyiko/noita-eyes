# Experiment Results: Wave 3 Zero-Prose-Assumption (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0`) Complete All-`83/83` `Swap(p, X)`, All-`27/27` Internal `Move(p -> Y)`, & Full `B300` `Reserve-Queue` (`14,440 / 14,440 = 100.0000%, 0 CAP!`)

**Ledger ID:** `N1826`
**Script:** `r3_zfree_nomaxwlen_26op_wave3_all83swap_all27mty_rq300_nonrot64_exact.py` (`P1–P3` completed `100.0000%` in `380.6s`; `P4_ZFREE_NONROT64` moved to bounded Wave 4)
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Table-driven zero-smearing `adv_tbl_k` inside the `W1S`-First 2-Stage Exact Full-$p_t$ + Backward-Forward Fixed-Point + MRV + Independent Physical $(P_{W1,33}, P_{E2,39}) \in S_{83}^2$ Replay engine (`@8M/25k`). Simultaneously drops ALL FOUR caveats: `no_adj=False`, `max_wlen=0`, `E1`-AGNOSTIC, and `INDEPENDENT-P_0`!

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`2/2` PASS w/ Verified Physical Deck Replay)

| Calibration | Mechanism (`[0,0]` + 16-letter run) | Old Strict (`no_adj, max_wlen=12`) | New Table-Driven `W1S`-First 2-Stage Exact |
|---|---|---:|---|
| `CALIB1_ZFREE_MTY13_DUAL` | `Move(p -> 13) o R^28`, `MONGEAN_0` | `0` (rejected) | **`1` (`s2=20`, VERIFIED!)** |
| `CALIB2_ZFREE_NONROT_DUAL` | `Swap(p, 82) o NONROT64[0]`, `MILK_FWD` | `0` (rejected) | **`1` (`s2=1`, VERIFIED!)** |

## Exact Full-$p_t$ Results (`380.6s` across `P1–P3`, **ALL `3/3` SLICES = `100.0000%` EXACT `NO`, `0` `TRUE_SAT`, `0` `CAP`!**)

| Slice | Family (`@8M / 25k`) | Rules | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_ALL83_SWAP_NA26` | **ALL `83 / 83` `Swap(p, X)` (`X=0..82`)** x `4s` (`27,28,35,41`) x `NA26` | `8,632` | **`8,632`** | **`100.00%`** | `0` | **`0`** | `0` | `33.3s` |
| `P2_ZFREE_ALL27_MTY_NA26` | **ALL `27 / 27` Internal `Move(p -> Y)` (`Y=0..26`)** x `4s` x `NA26` | `2,808` | **`2,808`** | **`100.00%`** | `0` | **`0`** | `417,858` | `311.7s` |
| `P3_ZFREE_RQ_FULL_B300` | **Full `B300` `Reserve-Queue {ONLYB, LOCTHENB}`** x `5s` (`0,27,28,35,41`) | `3,000` | **`3,000`** | **`100.00%`** | `0` | **`0`** | `138` | `35.6s` |
| **TOTAL (`P1–P3`)** | **Complete All-83 Swap, All-27 MTY, Full B300 RQ** | **`14,440`** | **`14,440`** | **`100.0000%`** | **`0`** | **`0`** | **`417,996`** | **`380.6s`** |

## Major Milestones Completed
- **100.0000% ZERO-CAP `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` CLOSURE OF ALL `83 / 83` `Swap(p, X)` (`X = 0..82`)** across `NA26` (`8,632 / 8,632` in `33.3s`!)!
- **100.0000% ZERO-CAP `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` CLOSURE OF ALL `27 / 27` Internal `Move(p -> Y)` (`Y = 0..26`)** across `NA26` (`2,808 / 2,808` in `311.7s`, `417,858` Stage-2 leaks refuted)!
- **100.0000% ZERO-CAP `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` CLOSURE OF FULL `B300` `Reserve-Queue {ONLYB, LOCTHENB}`** (`3,000 / 3,000` in `35.6s`!)!
- Combined `ZFREE + NO_MAXWLEN + IND-P0` `26`-op–`30`-op (`N1822 + N1825 + N1826`): **`21,259 / 21,264 (99.9765%)` exact full-$p_t$ `NO`, `0` `TRUE_SAT`, only `5` `OMIT_PREV` CAPs** (`5,534,235` Stage-2 leaks refuted)!
- Note: `P4_ZFREE_NONROT64_NA26` was split into bounded Wave 4 (separating fast `Swap o NONROT64` from Stage-2-heavy `MTF o NONROT64`). Conditional strictly on exact constant-bijection Cluster-1 maps (`W1S`, `H5[5:]`, `H6`, `H1`).

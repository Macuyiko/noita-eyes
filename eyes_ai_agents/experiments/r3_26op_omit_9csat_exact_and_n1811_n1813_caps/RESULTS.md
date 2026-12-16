# Experiment Results: 2-Stage Exact Audit of All `9` `N1818` `OMIT_PREV` Coarse `cSAT`s & High-Cap (`15M–25M`) Closure of `N1811`, `N1813` (`ZFREE`), & `N1818 P2`

**Ledger ID:** `N1821`
**Script:** `r3_26op_omit_9csat_exact_and_n1811_n1813_caps.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).

## Mandatory Calibration (`1/1` PASS w/ Verified Physical $P_0 \in S_{83}$ Replay)
- `CALIB1 OMIT_MTF_S1_EXACT` (direct planted arbitrary-$P_0$ Shift-Down `OMIT_PREV` `MTF(p) o R^1`, `MONGEAN_0`): **`status=1`, `s2_calls=1` (verified full physical $P_0 \in S_{83}$ replay across all `176` emissions!)**.

## Part 1: 2-Stage Exact Full-$p_t$ Audit of `N1818 P1_26OP_OMIT_PREV_B300` (`9` `cSAT` + `121` `CAP`, `@20M/25k`, `1,713.1s`)

All `9/9` Stage-1 coarse `cSAT`s (`op=0, Y=0`, `MTF(p)` conservative-union smearing) and all `121` `CAP`s were audited with Stage-2 Backward-Forward Fixed-Point + MRV Full-`slot_t` + Physical $P_0$ Replay verification (**`101,332`** Stage-2 coarse leaks refuted, **`0` `TRUE_SAT`**!):

| `#` | Rule (`op=0, Y=0`, `MTF`) | Stage-2 Exact Verdict | Stage-2 Leaks Refuted |
|---:|---|---|---:|
| `1` | `s=82, B=MILK_INV` | `CAP` (`status=2`) | `99,607` |
| `2` | `s=82, B=PILES_4_REV` | **`NO` (`status=0`)** | `7` |
| `3` | `s=82, B=PILES_5_INV` | `CAP` (`status=2`) | `193` |
| `4` | `s=82, B=PILES_7_REV` | **`NO` (`status=0`)** | `12` |
| `5` | `s=82, B=PILES_8_FWD` | **`NO` (`status=0`)** | `204` |
| `6` | `s=82, B=PILES_8_INV` | `CAP` (`status=2`) | `98` |
| `7` | `s=82, B=PILES_9_INV` | **`NO` (`status=0`)** | `0` |
| `8` | `s=82, B=INV83` | **`NO` (`status=0`)** | `2` |
| `9` | `s=2,  B=NC_41` | `CAP` (`status=2`) | `1,209` |

- **`cSAT(9)`:** **`5/9` exact full-$p_t$ `NO`**, **`0` `TRUE_SAT`**, `4` `CAP`.
- **`CAP(121)`:** **`104/121` exact full-$p_t$ `NO`**, **`0` `TRUE_SAT`**, `17` `CAP`.
- **Combined `N1818 P1` (`5,202` rules):** **`5,181 / 5,202 (99.60%)` exact `NO`, `0` `TRUE_SAT`, `21` `CAP`**.

## Parts 2–4: High-Cap (`15M–25M`) Closure Summary (`4,750.0s` total, `0` `TRUE_SAT` / `0` `SAT` / `0` `cSAT`)

| Slice | Family & Cap | Total Rules | Prefilter `@500k` | Exact `NO` | `% NO` | `SAT/cSAT` | `REM_CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_N1818_OMIT_EXACT_20M` | `N1818 P1` `9 cSAT + 121 CAP` `@20M/25k` | `130` | `130` (`@4M`) | `109` | `83.85%` | `0` | `21` | `1,713.1s` |
| `P2A_N1811_TOG34_20M` | `N1811` `M=3,4` Space-Toggled `26`-op `B300` `@20M` | `4,800` | `1,810` | **`4,800`** | **`100.00%`** | `0` | **`0`** | `549.7s` |
| `P2B_N1811_P5_20M` | `N1811` Period-5 Time-Clocked `26`-op `B300` `@20M` | `4,800` | `555` | **`4,800`** | **`100.00%`** | `0` | **`0`** | `159.8s` |
| `P2C_N1811_NONROT_9U_25M` | `9` zr non-rot `U_0` x `4 ops` x `NA26` `@25M` | `936` | `278` | `935` | `99.89%` | `0` | `1` | `374.3s` |
| `P3A_N1813_ZF_P5_15M` | `N1813` `ZFREE` Period-5 / Every-5th `B300` `@15M` | `3,600` | `2,398` | **`3,600`** | **`100.00%`** | `0` | **`0`** | `493.0s` |
| `P3B_N1813_ZF_FIN_K29_15M` | `N1813` `ZFREE` Finnish `K=29` `B300` `@15M` | `1,500` | `983` | **`1,500`** | **`100.00%`** | `0` | **`0`** | `362.9s` |
| `P3C_N1813_ZF_OMIT_15M` | `N1813` `ZFREE` Shift-Down `OMIT_PREV` `@15M` | `1,134` | `529` | `1,132` | `99.82%` | `0` | `2` | `580.3s` |
| `P4_N1818_NOSP_K26_15M` | `N1818 P2` No-Space `K=26` `26`-op `B300` `@15M` | `3,000` | `549` | `2,998` | `99.93%` | `0` | `2` | `166.5s` |
| **TOTAL AUDITED** | **All 8 Slices** | **`19,900`** | — | **`19,874`** | **`99.8693%`** | **`0`** | **`26`** | **`4,750.0s`** |

## Major Milestones Completed
- **ALL `14,400 / 14,400 (100.0000%, 0 cSAT, 0 CAP)`** of `N1811`'s three brand-new `26`-op state-machine families (`M=3,4` Space-Toggled `4,800/4,800`, Period-5 Time-Clocked `4,800/4,800`, Word-Length-Cut & Skip-Short `4,800/4,800`) are now **100% closed**!
- **Combined `N1813` `ZFREE + NO_MAXWLEN + E1-AGNOSTIC`** (`11,984` rules across `B300` `TOG2..4`, `P5/Every5`, `No-Space K=26`, `Finnish K=29`, `OMIT_PREV`, & `NA26` `K=29/37`) is now **`11,982 / 11,984 (99.9833%, 0 SAT, only 2 OMIT_PREV CAPs remaining!)`** — **`100.0000%`** on `TOG2..4`, `P5/Every5`, `No-Space K=26`, `Finnish K=29`, and `Alnum K=37`!
- Note on `P2C`: the inline generator loop produced `9` zero-repeat non-rotation `U_0`'s (`936` rules, `935/936 = 99.89%`) rather than all `64` `NONROT64` rules from `N1811 P4`; the remaining `N1811 P4` `NONROT64` CAPs remain open for a targeted `25M` pass. All `26` remaining CAPs remain strictly `UNKNOWN`.

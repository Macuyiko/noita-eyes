# B-Independent P_0 Screen with Non-`R^s` Ordinary Step `U_0` (`122` Card Shuffles & Multiplicative Scalings)

- **Ledger ID:** `N1304`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_nonrs_u0_shuffles.py` (24-thread Numba).

## Motivation & Model

All prior `B`-independent `P_0` screens (`50.2B+` decks in `N1268`–`N1303`) assumed the ordinary (non-trigger) step before the first space is a cyclic shift $U_0 = R^s$. Here we drop $U_0 = R^s$ completely and test **$122$ unique non-$R^s$ $U_0$ permutations**:
- All `43` catalog card shuffles (`FARO_OUT`, `FARO_IN`, `MONGEAN_0/1`, `MILK_FWD/INV`, `REV`, `REV_HALF0/1`, `REV_BOTH_HALF`, `PILES_2..9`, `JOSEPHUS_2/3`, etc.) plus their unique inverses,
- All `81` non-trivial pure multiplicative scalings $U_0(x) = a \cdot x \bmod 83$ ($a \in \{2..82\}$).

Completely independent of `B` (valid for ANY arbitrary unknown secret $B \in S_{83}$). Tested across `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), `shift_t0 in {0, 1}`, and all opening patterns (`pos 3..5` space + 5-letter no-space `F4`).

## Planted Calibration

- `PM_FLR_BWD`, `seed=1600000456`, `U_0 = FARO_OUT`, `sh=1`, `SP0_A1` (`"the "` / `"this "`): **`found=True` (`code=112`)** (`PASS`).

## Results (`160M` seeds × `8` PRNGs = `1.28B` decks × `122` `U_0` = `156.2B` `(P_0, U_0)` pairs)

Seed range per PRNG: `0..10,000,000` + Unix `2017-01-01..2021-10-01` (`1,483,228,800..1,633,228,800`).

| PRNG | Decks | `(P_0, U_0)` Pairs | Raw Hits | `hi_prec` | `harc <= 18` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `PM_FLR_BWD` | 160M | 19.5B | 14 | 14 | 0 | 30.69s |
| `PM_FLR_FWD` | 160M | 19.5B | 14 | 14 | 0 | 30.28s |
| `PM_MOD_BWD` | 160M | 19.5B | 6 | 5 | 0 | 32.36s |
| `MSVC_BWD` | 160M | 19.5B | 14 | 14 | 0 | 29.38s |
| `MSVC_FWD` | 160M | 19.5B | 11 | 10 | 0 | 25.13s |
| `MSVC12_BWD` | 160M | 19.5B | 14 | 14 | 0 | 31.75s |
| `GLIBC_BWD` | 160M | 19.5B | 10 | 10 | 0 | 24.32s |
| `MT19937_BWD` | 160M | 19.5B | 16 | 15 | 0 | 45.48s |
| **Total** | **1.28B** | **156.2B** | **99** | **96** | **0** | **249.41s** |

- All `99` raw hits have random `pos 0` header spreads (`harc = 39..67`) and gibberish/non-coherent pairs (`stony/stran`, `react/resid`, `swamp/swiss`, `shrie/shots`, `could/comin`, `spoof/spiny`, or out-of-alphabet post-word symbols). **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** Non-$R^s$ ordinary step $U_0$ in the `122`-perm catalog (card shuffles + inverses + `MUL_2..82`), `8` core PRNGs × `160M` seeds = `156.2B` `(P_0, U_0)` pairs, arbitrary unknown $B \in S_{83}$, `3` layouts, `sh in {0, 1}`.
- **Revisit condition:** Reopen only for `OMIT_PREV` non-$R^s$ `U_0`, unsearched non-$R^s$ `U_0` permutations (e.g., arbitrary secret `U_0`), or unsearched PRNG seeds.

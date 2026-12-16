# 100% Exhaustive All-`6,806` Uncoupled `(s_c, s_v)` Commuting 3-Class XGAK Sweep (`54,448` Arbitrary-Deck Rules)

- **Ledger ID:** `N1311`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_commuting_3class_all6806_pairs.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver `run_3gen_batch`, full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` replay, `maxw=12`, `300k` cap).

## Motivation & Model

Directly targets the **only balanced-letter-partition `n`-Class XGAK architecture** compatible with the `19` exact position-by-position literal re-syncs in `E1/W1` + `E4/E5` + `W4/E5` (commuting letter generators $U_{\text{cons}} = R^{s_c}, U_{\text{vowel}} = R^{s_v}$ paired with non-commuting space shuffle $U_{\text{sp}} = B$). Closes `N1260` / `N1299`'s revisit condition by exhausting **100.000% of ALL $83 \times 82 = 6,806$ arbitrary uncoupled distinct pairs $(s_c, s_v) \in \mathbb{Z}_{83}^2$ ($s_c \neq s_v$, including $s_c = 0$ and $s_v = 0$)** for English 5-vowel `VOWELS_5 = {a, e, i, o, u}` across `8` flagship `B` permutations (`54,448` arbitrary-deck rules).

## Planted Calibration

- Arbitrary random $P_0 \in S_{83}$, `VOWELS_5`, uncoupled `s_c = 13`, `s_v = 47`, `MONGEAN_0`: **`status=1`, `nodes=459,086`, `leaves=130,300`** (`PASS`).

## Results (`8` Flagship `B` × ALL `6,806` Uncoupled `(s_c, s_v)` Pairs)

| `B` Permutation | Pairs `(s_c, s_v)` | `NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `MONGEAN_0` | 6,806 | **6,806** | 0 | **0** | 211.95s |
| `MONGEAN_1` | 6,806 | **6,806** | 0 | **0** | 204.25s |
| `FARO_OUT` | 6,806 | **6,806** | 0 | **0** | 179.31s |
| `FARO_OUT_INV` | 6,806 | **6,806** | 0 | **0** | 195.27s |
| `FARO_IN` | 6,806 | **6,806** | 0 | **0** | 210.35s |
| `MILK_FWD` | 6,806 | **6,768** | 0 | 38 | 189.82s |
| `REV` | 6,806 | **6,806** | 0 | **0** | 30.07s |
| `PILES_3_FWD` | 6,806 | **6,806** | 0 | **0** | 171.37s |
| **Total** | **54,448** | **54,410** | **0** | **38** | **1,392.39s** |

- `7` of `8` flagship `B`s (`MONGEAN_0`, `MONGEAN_1`, `FARO_OUT`, `FARO_OUT_INV`, `FARO_IN`, `REV`, `PILES_3_FWD`) are **`100.000%` strictly proven `NO` (`0 CAP`)** across every single uncoupled `(s_c, s_v)` pair in $\mathbb{Z}_{83}^2$. Overall: **`54,410 / 54,448` (`99.93%`) strictly proven `NO`, `0 SAT`, `38 CAP`**.

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 Plain `K=27` commuting 3-Class XGAK (`VOWELS_5` -> `R^{s_v}`, consonants -> `R^{s_c}`, space -> `B`), all `6,806` uncoupled pairs `s_c != s_v`, `8` flagship `B`s, `maxw=12`, `300k` cap.
- **Revisit condition:** Reopen for the `38` `MILK_FWD` CAPs, other `B` perms, other 3-class letter partitions (halves/parity/ETAOIN), `OMIT_PREV` commuting 3-Class, or unknown arbitrary $B \in S_{83}$.

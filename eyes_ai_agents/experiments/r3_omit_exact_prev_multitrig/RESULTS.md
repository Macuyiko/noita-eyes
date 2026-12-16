# Exact Prev-Symbol-Bounded `OMIT_PREV` Multi-Symbol Trigger 2-Class XGAK Sweep (`5,676` Rules)

- **Ledger ID:** `N1312`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_omit_exact_prev_multitrig.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver, full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` exact `prev_c` replay, `300k` node cap).

## Breakthrough Over `N1300`

`N1300` used a coarse over-approximation `T_om = T union (T+1)` that doubled trigger density and left `5,188 CAP` across 6 dense multi-symbol trigger classes. Here we map the live domain of the previous ciphertext symbol `prev_c` through $f_t^{-1}$ at every DFS node to extract exact sound bounds $[\text{min\_prev}, \text{max\_prev}] \subseteq [0, 82]$: plaintext slot $p$ maps to raw slot $p$ only if $\text{max\_prev} > p$, and to raw slot $p+1$ only if $\text{min\_prev} \le p$. This cuts trigger domain width nearly in half across the 22 lag-viable strides `s in {9..19, 64..74}` and resolves **`2,778` of `N1300`'s `5,188 CAPs`**.

## Planted Calibration

- Arbitrary random $P_0 \in S_{83}$, exact `OMIT_PREV`, `VOWELS_5 = {1, 5, 9, 15, 21}`, `MONGEAN_0`, `s=15`: **`status=1`, `nodes=1,810`** (`PASS`).

## Results (`43` Catalog `B` × `22` Lag-Viable Strides = `946` Rules/Class)

| Trigger Class | Rules | `NO` (vs `N1300`) | `SAT` | `CAP` (vs `N1300`) | Nodes | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `OMEX_SP_VOWELS_6` | 946 | **783** (was 120) | 0 | **163** (was 826) | 171,973,587 | 106.44s |
| `OMEX_VOWELS_5` | 946 | **779** (was 102) | 0 | **167** (was 844) | 179,955,745 | 158.49s |
| `OMEX_TOP5_ETAOI` | 946 | **784** (was 100) | 0 | **162** (was 846) | 179,766,406 | 114.44s |
| `OMEX_MOD3_EQ0` | 946 | **257** (was 77) | 0 | **689** (was 869) | 241,252,570 | 395.43s |
| `OMEX_VOWELS_6Y` | 946 | **475** (was 71) | 0 | **471** (was 875) | 220,522,957 | 236.41s |
| `OMEX_EVEN_PAR` | 946 | **188** (was 18) | 0 | **758** (was 928) | 246,990,477 | 1,046.03s |
| **Total** | **5,676** | **3,266** (was 488) | **0** | **2,410** (was 5,188) | **1,240,461,742** | **2,057.23s** |

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 exact `OMIT_PREV` multi-symbol trigger 2-Class XGAK (`K=27`, `max_r1=3`, space-pinned `d=0,3,8 => slot 0`) across `43` catalog `B` × `22` viable strides.
- **Revisit condition:** Reopen for the remaining `2,410` CAP rules (higher node cap) or unknown arbitrary $B \in S_{83}$. Note that `N1313` independently shows balanced multi-letter non-commuting triggers have $p \sim 10^{-6}$ against the `19` corpus literal re-syncs.

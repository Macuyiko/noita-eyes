# Generalized Josephus, Asymmetric Gilbreath/Riffle, 3-Packet Reversals (`REV3`), and `OMIT_PREV` Independent-Cut `B` Sweep (`1,653,246` Rules)

- **Ledger ID:** `N1316`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_josephus_gilbreath_3rev_b.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver + strict `verify_strict_omit` 4-map `H5+W1S+H1+H6` + 1-to-1 distinctness + `W1[63:93)` replay, `prose=True`, `maxw=12`, `300k` cap).

## Catalog (`13,121` Unique Non-Cyclic `B` Permutations in $S_{83}$)

1. **`JOSEPHUS` (`6,723` perms):** All generalized Josephus / Down-Under deals `JOSEPHUS(step, start)` for `step in 2..82`, `start in 0..82`.
2. **`RIFF_GILB` (`1,284` perms):** All asymmetric cut-and-riffle and Gilbreath shuffles (`cut c in 1..82`, out/in, `A/B` reversal variants, and inverses).
3. **`REV3` (`3,321` perms):** All 3-packet reversals `rev([0..a)) + rev([a..b)) + rev([b..83))` (`0 < a < b < 83`).
4. **`B_CUT` (`1,793` perms):** All `16` flagship `B` × `82` independent cuts $B \circ R^c$ and $R^c \circ B$ (extending `N1238` to `OMIT_PREV K=27/37`!).

## Planted Calibration

- `JOS_k7_s13`, Plain `s=35`, `K=27`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=3,267`** (`PASS`).

## Results

| Regime | Rules | Strict `NO` | Loose `SAT` | Strict `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `JGR_PLAIN_K27_ALL82` (`s=1..82`) | 1,075,922 | 1,075,898 | 0 | 0 | 24 | 525.39s |
| `JGR_OMIT_K27_V22` (22 viable strides) | 288,662 | **288,662** | 0 | 0 | **0** | 999.85s |
| `JGR_OMIT_K37_V22` (22 viable strides) | 288,662 | **288,661** | 6 | **0** | 1 | 5,925.58s |
| **Total** | **1,653,246** | **1,653,221** | **6** | **0** | **25** | **7,450.82s** |

- **Strict refutation of all `6` loose `OMIT_PREV K=37` hits (`verify_strict_omit`, 5M cap):**
  - `GILB_A_OUT_c37_INV s=9`: `st=0`, `nodes=205,050`, `leaves=13,230`, `strict_hits=0`
  - `MONGEAN_1_Rc5 s=9`: `st=0`, `nodes=202,096`, `leaves=12,045`, `strict_hits=0`
  - `Rc37_REV s=9`: `st=0`, `nodes=127,771`, `leaves=16,045`, `strict_hits=0`
  - `Rc79_REV_HALF0 s=9`: `st=0`, `nodes=58,873`, `leaves=2,492`, `strict_hits=0`
  - `REV_HALF1_Rc47 s=9`: `st=0`, `nodes=62,246`, `leaves=1,228`, `strict_hits=0`
  - `Rc47_REV_HALF1 s=9`: `st=0`, `nodes=42,136`, `leaves=802`, `strict_hits=0`

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 Plain `K=27` (`s=1..82`) and `OMIT_PREV K=27/37` (22 viable strides `s in {9..19, 64..74}`, `prose=True`, `maxw=12`) across all `13,121` Josephus/Gilbreath/`REV3`/`B_CUT` perms.
- **Revisit condition:** Reopen for the `25` CAP rules, Plain `K>27`, non-viable `OMIT_PREV` strides, or unknown arbitrary $B \in S_{83}$.

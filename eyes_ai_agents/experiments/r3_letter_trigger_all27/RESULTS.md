# N1334 — Arbitrary-Deck Non-Space Single-Letter (`k in 1..26`) & Multi-Letter 2-Class XGAK Triggers (`22,264` Rules)

## Motivation
Nearly all prior arbitrary-deck (`P_0 in S_83`) XGAK sweeps fixed the `B`-trigger to slot `0` (space, leftmost edge of `[0..K)`) with `no_adj=True` and `d=0` forced to trigger. This experiment tests **non-space single-letter triggers `p_trig in 1..26`** (`k=1..26`, `no_adj=False`, `d=0` completely unconstrained) across both Plain `K=27` and `OMIT_PREV K=27`, plus **5 multi-letter 2-Class `B`-trigger categories** (`{SP,E}`, `{A,E}`, `{E,T}`, `VOWELS_5`, `ETAOIN_6`) with sound multi-letter `E1/W1` handling.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** `solve_2class_mask` (sound `openD` + `remW`/`remE` + FastH5 + `check_h1_h6_and_w1s`, `d=0` unconstrained, `no_adj=False`, `max_wlen=0`).
- **Mandatory Planted Arbitrary-Deck Calibrations (`s=14, MONGEAN_0, K=27`, double triggers present, `d=0` non-trigger):**
  - Single-letter `k=5 ('E')` Plain `K=27`: **`status=1`**
  - Single-letter `k=5 ('E')` `OMIT_PREV K=27`: **`status=1`**
  - Multi-letter `{A, E} -> B` Plain `K=27` (with `E1/W1` diff block matching `{A,E}` at `pos 26`): **`status=1`**

## Real-Corpus Results (`22,264` arbitrary-deck rules, `278.94s`, 24-thread Numba)
| Sweep | Rules | `NO` | Valid `SAT` | `CAP` | Notes |
|---|---:|---:|---:|---:|---|
| `ALL26_LET_FLAG16_PLAIN_K27` (`k=1..26 x 16 B x 22 s`) | `9,152` | `9,152` | `0` | `0` | `21.32s` (`100% NO`) |
| `KEY6_CAT43_PLAIN_K27` (`{A,E,I,N,O,T} x 43 B x 22 s`) | `5,676` | `5,676` | `0` | `0` | `11.21s` (`100% NO`) |
| `KEY6_CAT43_OMIT_K27` (`{A,E,I,N,O,T} x 43 B x 22 s`) | `5,676` | `2,521` | `0` | `3,155` | All `132` coarse hits (`6 x 22`) were `REV_HALF1` (fixes `0..40`, degenerates to `hW1=id`); `0/132` survive `no_adj=T, mw=12`. |
| `2CLASS_SP_PLUS_E_FLAG16` (`{0,5} x 16 B x 22 s`) | `352` | `316` | `0` | `36` | All `22` coarse hits were `REV_HALF1` (`hW1=id`). |
| `2CLASS_A_PLUS_E_FLAG16` (`{1,5} x 16 B x 22 s`) | `352` | `328` | `0` | `24` | All `22` coarse hits were `REV_HALF1` (`hW1=id`). |
| `2CLASS_E_PLUS_T_FLAG16` (`{5,20} x 16 B x 22 s`) | `352` | `247` | `0` | `105` | All `22` coarse hits were `REV_HALF1` (`hW1=id`). |
| `2CLASS_VOWELS_5_FLAG16` (`{1,5,9,15,21} x 16 B x 22 s`) | `352` | `99` | `0` | `253` | All `15` coarse hits were `REV_HALF1` (`hW1=id`). |
| `2CLASS_ETAOIN_6_FLAG16` (`{1,5,9,14,15,20} x 16 B x 22 s`) | `352` | `87` | `0` | `265` | All `15` coarse hits were `REV_HALF1` (`hW1=id`). |
| **Total** | **`22,264`** | **`18,426` (`82.76%`)** | **`0`** | **`3,838`** | **`100% NO` on all `14,828` Plain single-letter rules!** |

## Scope Boundary
Excludes all `18,426` proven-`NO` arbitrary-deck single-letter (`k=1..26`) and multi-letter 2-Class XGAK rules under `K=27`, `d=0` unconstrained, `no_adj=False`, and Cluster-1 `H5`/`W1S`/`H1`/`H6`/`E1` alignment. Does not exclude the `3,838` `CAP` `OMIT`/dense-multi-letter rules or non-catalog `B`.

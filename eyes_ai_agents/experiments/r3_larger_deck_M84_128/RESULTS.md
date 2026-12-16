# N1278: Larger-Deck `M > 83` Right-Action R3 Sweep — All `45` Integer Deck Sizes `M = 84..128` (`226,800` Rules)

## 1. Motivation & Scope
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Every prior ledger entry (`B01`–`N1277`, >5.5M rules) hardcoded deck size `M = 83`. Larger decks `M in 84..128` (including `M = 84` = `83 + 1` joker / `C(9,3)`, `M = 85` = `83 + 2` jokers, `M = 94/95` = Petri `F2/F14/F15` printable ASCII `32..126`, `M = 125` = `5^3` 3-eye trigram space, `M = 128` = 7-bit ASCII) with `83` observed symbols embedded in `S_M` preserve all `15` corpus isomorphs and naturally produce `L1 = 0, L2 ~ 0..3, L3 ~ 0..3, L4 ~ 11` even in Plain `R^s` (no `OMIT_PREV` required).
- **Solver:** Generalized 2-`uint64` (`128`-bit) arbitrary-deck (`P_0 in S_M`) Cluster-1 solver (`scratch/r3_larger_deck_M_numba.py`) with full 4-map (`H5 + W1S + H1 + H6`) + intra-component 1-to-1 distinctness + `W1[63:93)` replay (`max_wlen=12`, `no_adj`, `300k` cap).
- **Calibration:** All 4 arbitrary-`P_0` planted witnesses recovered `status=1`:
  - `M=84 s=35 MONGEAN_0`: `5,542` nodes, `104` leaves
  - `M=95 s=29 MONGEAN_0`: `492` nodes, `25` leaves
  - `M=125 s=31 MONGEAN_0`: `3,398` nodes, `878` leaves
  - `M=128 s=37 MONGEAN_0`: `58,400` nodes, `17,644` leaves
- **Scope:** Every integer `M = 84..128` (`45` deck sizes) × `16` canonical `M`-card shuffles (`MONGEAN_0/1`, `FARO_OUT/IN + INV`, `MILK_FWD/INV`, `REV`, `REV_HALF0`, `REV_BOTH_HALF`, `PILES_2_REV/3_FWD/4_FWD/5_FWD`, `JOSEPHUS_2`) × all `(M - 1)` strides = `75,600` rules per regime (`226,800` rules total).

## 2. Results (`151.1s` total, 24-thread Numba)
| Regime (`ALL M = 84..128`) | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `PLAIN_K27` | 75,600 | 75,600 | 0 | 0 | 26.55s |
| `PLAIN_K37` | 75,600 | 75,600 | 0 | 0 | 39.23s |
| `OMIT_K27` | 75,600 | 75,521 | 0 | 79 | 85.28s |
| **Total** | **226,800** | **226,721** | **0** | **79** | **151.1s** |

- **Zero SAT** across all `45` deck sizes `M = 84..128` (`100%` proven `NO` with `0 CAP` on all `151,200` Plain `K=27` & `K=37` rules).

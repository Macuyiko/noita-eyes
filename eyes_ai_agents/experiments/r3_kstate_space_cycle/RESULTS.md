# N1279: 3-State and 4-State Cycling Space-Shuffle / Word-Phase R3 Sweep (`42,312` Rules)

## 1. Model & Scope
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** `m`-state (`m in {3, 4}`) phase-cycling right-action R3 (`ph -> (ph + 1) mod m` on every space; all initial phases `ph0 in 0..m-1` at pos `25` enumerated exhaustively, with exact phase-sync enforcement across `H5`, `W1S`, `H6`, `H1`), directly testing Petri `D9` ("four named pan orders cycling on events") and sparse every-3rd/4th-space `B` triggers (`scratch/r3_kstate_space_cycle_numba.py`, full 4-map + strict 1-to-1 distinctness + `W1[63:93)` replay, `300k` cap).
- **Calibration:** Planted arbitrary-`P_0` `M1_EVERY3` (`R35 + MONGEAN_0`) recovered `status=1` (`1,174` nodes, `8` leaves).
- **Scope:** `8` Plain `K=27` modes + `4` `OMIT_PREV K=27` modes × `43` catalog `B` × `82` strides = `3,526` rules/mode (`42,312` rules total).

## 2. Results (`34.6s` total, 24-thread Numba)
| Mode | States `m` | Space/Letter Rule | NO | SAT | CAP | Time |
|---|---:|---|---:|---:|---:|---:|
| `M1_EVERY3_PL27` | 3 | space -> `(B, R^s, R^s)` | 3,526 | 0 | 0 | 6.86s |
| `M2_EVERY4_PL27` | 4 | space -> `(B, R^s, R^s, R^s)` | 3,526 | 0 | 0 | 0.65s |
| `M3_POW3_PL27` | 3 | space -> `(B, B^2, B^3)` | 3,526 | 0 | 0 | 2.20s |
| `M4_POW4_PL27` | 4 | space -> `(B, B^2, B^3, B^4)` | 3,526 | 0 | 0 | 1.00s |
| `M5_INV_RS_PL27` | 3 | space -> `(B, B^-1, R^s)` | 3,526 | 0 | 0 | 1.35s |
| `M6_INV_REV_PL27` | 3 | space -> `(B, B^-1, REV)` | 3,526 | 0 | 0 | 1.03s |
| `M7_D9_MIX4_PL27` | 4 | space -> `(B, REV, FARO_OUT, B^-1)` | 3,526 | 0 | 0 | 0.64s |
| `M8_DIR3_PL27` | 3 | letters -> `(R^s, R^{-s}, R^{2s})`, sp -> `B` | 3,526 | 0 | 0 | 2.20s |
| `M1_EVERY3_OMIT` | 3 | `OMIT_PREV` space -> `(B, R^s, R^s)` | 3,523 | 0 | 3 | 4.43s |
| `M2_EVERY4_OMIT` | 4 | `OMIT_PREV` space -> `(B, R^s, R^s, R^s)` | 3,524 | 0 | 2 | 1.85s |
| `M3_POW3_OMIT` | 3 | `OMIT_PREV` space -> `(B, B^2, B^3)` | 3,525 | 0 | 1 | 10.44s |
| `M7_D9_MIX4_OMIT` | 4 | `OMIT_PREV` space -> `(B, REV, FARO_OUT, B^-1)` | 3,526 | 0 | 0 | 1.97s |
| **Total** | — | **`42,312` rules** | **42,306** | **0** | **6** | **34.6s** |

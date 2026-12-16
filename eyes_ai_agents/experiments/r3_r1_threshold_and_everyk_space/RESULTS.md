# N1335 — Petri `R1`/`R4` Accumulation-Threshold & Every-`k`-th-Space Arbitrary-Deck Triggers (`13,244` Rules)

## Motivation
Motivated directly by Petri Purho's #1 signature trigger design in [RS02_creator_code_other.md](../../docs/RS02_creator_code_other.md) (`R1` Market Instability rising-hazard reset and `R4` NoMoreMeat pile-full count threshold): instead of firing `B` on every space, an accumulation counter gates when `B` fires, making `B` genuinely rare (`~4–9%`) while preserving `E1/W1` and `E4/E5` literal re-syncs and all 12 bijective isomorphs. Prior XGAK sweeps forced `p == 0` to always fire `B`, missing these models 100% of the time.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Modes:**
  1. `LONG_WORD_T` (`T in {3, 4, 5, 6, 7}`): space fires `B` iff preceding word length `>= T`, else fires `R^s` and resets `wlen = 0` (exhaustively checks all initial `w0 in 0..7` at `pos 25`).
  2. `EVERY_K_SP` (`k in {2, 3}`): space increments `sp_cnt`; `B` fires iff `sp_cnt % k == 0`, else fires `R^s` (checks all initial phases `0..k-1` at `pos 25` and exact phase match at `H5`/`W1S`/`H6`/`H1`).
- **Mandatory Planted Arbitrary-Deck Calibrations (`s=14, MONGEAN_0, K=27`):**
  - `MODE1_T4_PLAIN`: **`status=1`**
  - `MODE1_T4_OMIT`: **`status=1`**
  - `MODE2_K2_PLAIN`: **`status=1`**
  - `MODE2_K2_OMIT`: **`status=1`**

## Real-Corpus Results (`13,244` arbitrary-deck rules, `36.54s`, 24-thread Numba)
All `43` catalog `B` × `22` viable strides `s in {9..19, 64..74}` = `946` rules per sub-sweep (`K=27`, `max_wlen=12`, full 4-map `H5+W1S+H1+H6` + `W1[63:93)` replay):
| Mode | Plain `K=27` | `OMIT_PREV K=27` |
|---|---|---|
| `LONG_WORD_T3` (`wlen >= 3`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| `LONG_WORD_T4` (`wlen >= 4`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| `LONG_WORD_T5` (`wlen >= 5`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| `LONG_WORD_T6` (`wlen >= 6`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| `LONG_WORD_T7` (`wlen >= 7`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| `EVERY_2ND_SP` (`k = 2`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| `EVERY_3RD_SP` (`k = 3`) | `946/946 NO` (`0 SAT, 0 CAP`) | `946/946 NO` (`0 SAT, 0 CAP`) |
| **Total** | **`6,622 / 6,622 NO`** | **`6,622 / 6,622 NO`** |

**Grand Total:** **`13,244 / 13,244` (`100.000%`) `NO`, `0 SAT`, `0 CAP`**.

## Scope Boundary
Excludes all `13,244` tested arbitrary-deck (`P_0 in S_83`) `LONG_WORD_T` (`T=3..7`) and `EVERY_K_SP` (`k=2,3`) rules across the `43` catalog `B` and `22` viable strides (`K=27`, `no_adj=True`, `max_wlen=12`, Cluster-1 `H5`/`W1S`/`H1`/`H6`/`E1` alignment). Does not exclude non-catalog `B`, wider `K > 27`, or value-weighted accumulators `acc += f(p_t)`.

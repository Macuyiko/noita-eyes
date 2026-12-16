# N1267: Multi-Symbol Trigger Class R3 Sweep (`MT_FAST`, 10 Trigger Classes, 35,260 Rules)

## 1. Model & Scope
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** Multi-symbol trigger R3 (`K=27`, `p in T -> B`, `p in S \ T -> R^s`) with space-pinned `E1/W1` diff boundaries (`d=0, 3, 8 => slot 0`), full 4-map (`H5 + W1S + H1 + H6`) + strict 1-to-1 slot distinctness + `W1[63:93)` replay (`300k` node cap, `scratch/r3_vowel_parity_trig_fast.py`).
- **Calibration:** Planted arbitrary-`P_0` `VOWELS_5` (`status=1`, `7,689` nodes, `3` leaves) and `EVEN_PARITY_14` (`status=1`, `13,463` nodes, `66` leaves) recovered `100%`.
- **Scope:** All `43` catalog `B` × `82` strides = `3,526` rules per class across `10` trigger classes (`35,260` rules total).

## 2. Results (`1,190.2s` total, 24-thread Numba)
| Trigger Class `T` | `|T|` | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `VOWELS_5` (`a,e,i,o,u`) | 5 | 3,514 | 0 | 12 | 65.38s |
| `VOWELS_6_Y` (`a,e,i,o,u,y`) | 6 | 3,504 | 0 | 22 | 76.69s |
| `SP_VOWELS_6` (`space + a,e,i,o,u`) | 6 | 3,516 | 0 | 10 | 64.75s |
| `EVEN_PARITY` (`p % 2 == 0`, Petri `E2`) | 14 | 2,865 | 0 | 661 | 138.24s |
| `ODD_PARITY` (`p % 2 == 1`) | 13 | 2,317 | 0 | 1,209 | 136.54s |
| `FIRST_HALF_13` (`a..m`) | 13 | 1,957 | 0 | 1,569 | 145.21s |
| `SEC_HALF_13` (`n..z`) | 13 | 2,166 | 0 | 1,360 | 243.54s |
| `LOW_HALF_14` (`sp,a..m`) | 14 | 2,843 | 0 | 683 | 179.56s |
| `TOP5_ETAOI` (`e,t,a,o,i`) | 5 | 3,510 | 0 | 16 | 99.18s |
| `MOD3_EQ0` (`p % 3 == 0`) | 9 | 3,399 | 0 | 127 | 121.28s |
| **Total (`35,260` rules)** | — | **29,591** | **0** | **5,669** | **1,190.2s** |

- **Zero SAT** across all `35,260` rules (`29,591` proven NO, `5,669` capped at `300k` nodes).

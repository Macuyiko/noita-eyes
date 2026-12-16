# N1281: All `9,882` 1-Line C++ STL `std::rotate(a, b, c)` Sub-Deck Packet Cuts as `B` (`1,245,132` Rules)

## 1. Scope & Motivation
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Tests all `3` canonical families of 1-line C++ `<algorithm>` `std::rotate(deck.begin()+a, deck.begin()+b, deck.begin()+c)` sub-deck packet cuts (swapping two adjacent packets while leaving the rest of the deck fixed — zero prior coverage in `ledger.csv`, easily moving `>= 17` cards consistent with `N1066`):
  - Prefix cuts `std::rotate(0, b, c)` (`0 < b < c < 83`)
  - Suffix cuts `std::rotate(a, b, 83)` (`0 < a < b < 83`)
  - Slot-0-fixing cuts `std::rotate(1, b, c)` (`1 < b < c <= 83`)
  - Deduplicated non-cyclic total: **`9,882` unique `B` permutations**.
- **Calibration:** Planted arbitrary-`P_0` `ROT_0_23_65 + R^35 K=27` recovered `status=1` (`6,355` nodes, `340` leaves).

## 2. Results (`2,202.8s` total, 24-thread Numba)
| Regime | Rules | Strict NO | Loose SAT | Strict SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|---:|
| `STDROT_OMIT_K27_V22` (`9,882 B x 22 viable s`) | 217,404 | 217,404 | 0 | 0 | 0 | 393.98s |
| `STDROT_OMIT_K37_V22` (`9,882 B x 22 viable s`) | 217,404 | 217,404 | 45 | 0 | 0 | 1,528.73s |
| `STDROT_PLAIN_K27` (`9,882 B x 82 s`) | 810,324 | 810,312 | 0 | 0 | 12 | 280.11s |
| **Total** | **1,245,132** | **1,245,120** | **45** | **0** | **12** | **2,202.8s** |

- All `45` loose hits in `STDROT_OMIT_K37_V22` were strictly verified via `verify_strict_omit` (full 4-map `H5+W1S+H1+H6` + 1-to-1 slot distinctness + `W1[63:93)` replay) -> **`0` strict hits, `0 CAP`**.

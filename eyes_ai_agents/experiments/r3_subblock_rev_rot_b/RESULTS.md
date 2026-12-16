# N1269: All-Pairs Sub-Block Reversals `REV[a..b]` (3,321 perms) and Long Single-Card Moves `MOVE(a->b, |d|>=16)` (4,556 perms) Sweep (1,264,824 Rules)

## 1. Scope & Motivation
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Directly tests Petri Purho's `D9` block-reversal primitive (`REV[a..b]`, zero prior coverage in `ledger.csv`) and all long single-card moves `MOVE(a->b)` with `|b-a| >= 16` (moving `>= 17` cards, satisfying `N1066`'s `W4/E5` insertion lower bound) under arbitrary unknown `P_0 in S_83`.
- **Calibration:** Planted arbitrary-`P_0` `REV_12_58 + R^35 K=27` recovered `status=1` (`126` nodes, `2` leaves).

## 2. Results (`1,872.3s` total, 24-thread Numba)
| Regime | Rules | NO | Loose SAT | Strict SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|---:|
| `REV_BLOCK_PLAIN_K27` (`3,321 B x 82 s`) | 272,322 | 272,307 | 0 | 0 | 15 | 142.97s |
| `REV_BLOCK_PLAIN_K37` (`3,321 B x 82 s`) | 272,322 | 271,802 | 0 | 0 | 520 | 497.18s |
| `REV_BLOCK_OMIT_K27_V` (`3,321 B x 22 viable s`) | 73,062 | 73,062 | 0 | 0 | 0 | 67.73s |
| `REV_BLOCK_OMIT_K37_V` (`3,321 B x 22 viable s`) | 73,062 | 73,062 | 0 | 0 | 0 | 324.62s |
| `MOVE16_PLAIN_K27` (`4,556 B x 82 s`) | 373,592 | 373,592 | 0 | 0 | 0 | 238.09s |
| `MOVE16_OMIT_K27_V` (`4,556 B x 22 viable s`) | 100,232 | 100,232 | 0 | 0 | 0 | 93.17s |
| `MOVE16_OMIT_K37_V` (`4,556 B x 22 viable s`) | 100,232 | 100,232 | 0 | 0 | 0 | 508.54s |
| **Total** | **1,264,824** | **1,264,289** | **0** | **0** | **535** | **1,872.3s** |

- **Zero hits** across all `1,264,824` rules (`100%` proven `NO` with `0 CAP` on every `OMIT_PREV` and `MOVE16` regime).

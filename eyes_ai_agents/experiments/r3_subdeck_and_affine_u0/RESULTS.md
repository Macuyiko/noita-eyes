# N1274: Non-`R^s` `U0` Sweep — Sub-Deck/Split-Deck Rotations (`910` perms) and All `6,723` Non-Translation Affine `U0(x)=(ax+b)%83` (`159,024` Rules)

## 1. Scope & Motivation
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Tests non-`R^s` per-letter update steps `U0` paired with `16` flagship `B` (`U1`) under arbitrary unknown `P_0 in S_83` using `solve_general_u0_u1` (`openD` + `remW` + `remE` + `FastH5` + `W1S/H1/H6`, `200k` cap):
  1. `910` unique Sub-Deck & Split-Deck rotations `U0`: `FIX0_R{1..81}` (fixes space slot `0`, rotates `1..82`), `FIX82_R{1..81}` (Petri `D1`, rotates `0..81`), prefix rotations `m in {26,27,39,52,78,80,81}`, `FIX0` prefix rotations `m in {26,39,52,78}`, split-half `SP41_42` & `SP39_39` (same & opposite direction), and 3-block `SP27x3`.
  2. All `81 x 83 = 6,723` non-translation affine `U0(x) = (a*x + b) mod 83` (`a=2..82, b=0..82`), closing the `b in 2..82` fixed-point gap left by `N1243`, plus `OMIT_PREV K=27` across `b in {0,1,2,27,41,82}`.
- **Calibration:** Planted arbitrary-`P_0` `FIX0_R35 + MONGEAN_0 K=27` recovered `status=1` (`535` nodes, `1` leaf).

## 2. Results (`706.7s` total, 24-thread Numba)
| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `SUBDECK_U0_PLAIN_K27` (`910 U0 x 16 B`) | 14,560 | 14,560 | 0 | 0 | 79.41s |
| `SUBDECK_U0_PLAIN_K37` (`910 U0 x 16 B`) | 14,560 | 14,213 | 0 | 347 | 144.70s |
| `SUBDECK_U0_OMIT_K27` (`910 U0 x 16 B`) | 14,560 | 14,250 | 0 | 310 | 227.19s |
| `AFFINE_ALL_U0_K27` (`6,723 U0 x 16 B`) | 107,568 | 107,568 | 0 | 0 | 195.41s |
| `AFFINE_U0_OMIT_K27` (`486 U0 x 16 B`) | 7,776 | 7,776 | 0 | 0 | 60.02s |
| **Total** | **159,024** | **158,367** | **0** | **657** | **706.7s** |

- **Zero SAT** across all `159,024` non-`R^s` `U0` rules (`100%` proven `NO` with `0 CAP` on all `107,568` `AFFINE_ALL_U0_K27`, `7,776` `AFFINE_U0_OMIT_K27`, and `14,560` `SUBDECK_U0_PLAIN_K27`).

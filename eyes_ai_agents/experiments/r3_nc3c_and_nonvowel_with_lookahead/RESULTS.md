# N1342 — Lookahead 3-Class XGAK: Non-Commuting `{Consonants, Vowels, Space}` & Non-Vowel Commuting Partitions (`17,776` Arbitrary-Deck Rules)

## Motivation
Adds sound 3-generator 1-card forward opening (`openD` on `W1[1:25)`) and backward lookahead (`remW` on `W1[29:103)`, `remE` on `E2[34:118)`) to test two 0%-decided 3-Class arbitrary-deck (`P_0 in S_83`) XGAK families:
1. **Non-commuting 3-Class `{Consonants -> U_C, Vowels -> U_V, Space -> U_sp}`** (with exact C-V syllable alignment on `E1/W1` diff blocks `[25:29)` and `[33:37)`, bypassing `N1313`'s independent-letter assumption).
2. **Non-vowel commuting 3-Class `{Class A -> R^{s_0}, Class B -> R^{s_1}, Space -> B}`** (`ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`, `ETAOINSHR9`, with sound `i==0`/`d==4` `E1` entry narrowing for arbitrary swapped `A/B` orders inside diff blocks).

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** `solve_3gen_lookahead` (`K=27`, `max_wlen=12`, `cap=200,000`, full 4-map `H5+W1S+H1+H6` + `W1[63:93)` replay).
- **Mandatory Planted Arbitrary-Deck Calibrations:**
  - Non-commuting `(U_C = R^14, U_V = FARO_OUT, U_sp = MONGEAN_0)`: **`status=1`**.
  - Commuting `ALPH_HALVES` (`A..M / N..Z`, `s_0=35, s_1=70, MONGEAN_0`, swapped `A/B` orders in `E1/W1` diff blocks): **`status=1`**.

## Real-Corpus Results (`17,776` arbitrary-deck rules, `703.46s`, 24-thread Numba)
| Sweep | Rules | `NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|
| `NC3C_UC_RS_UV_USP_240` (`U_C=R^s, 240` flagship `U_V, U_sp`) | `5,280` | `87` | `0` | `5,193` | `295.32s` |
| `NC3C_UV_RS_UC_USP_56` (`U_V=R^s, 56` flagship `U_C, U_sp`) | `1,232` | `6` | `0` | `1,226` | `43.64s` |
| `NC3C_UC_RS_UV_F16_USP_RS` (`U_C=R^s, U_V=F16, U_sp=R^{0,1,2s,-s}`) | `1,408` | `235` | `0` | `1,173` | `47.90s` |
| `COMM3C_ALPH_HALVES` (`A..M / N..Z`, `16 B x 22 s x 7 rel`) | `2,464` | `348` | `0` | `2,116` | `71.27s` |
| `COMM3C_EVEN_ODD` (`16 B x 22 s x 7 rel`) | `2,464` | `243` | `0` | `2,221` | `74.13s` |
| `COMM3C_ETAOIN6` (`16 B x 22 s x 7 rel`) | `2,464` | `115` | `0` | `2,349` | `102.44s` |
| `COMM3C_ETAOINSHR9` (`16 B x 22 s x 7 rel`) | `2,464` | `90` | `0` | `2,374` | `68.74s` |
| **Total** | **`17,776`** | **`1,124`** | **`0`** | **`16,652`** | **`703.46s`** |

## Scope Boundary & Honest Cap Note
Excludes only the `1,124` proven-`NO` arbitrary-deck rules (`0 SAT`). The `16,652` `CAP` rules (`cap=200k` nodes) are **UNKNOWN, NOT exclusions**: without C-V run bounds (`ALPH_HALVES`, `EVEN_ODD`, `ETAOIN*`) or commuting arm deduplication (`NC3C`), 3-way `privE` branching (`<= 2,000` arms × `16` `privW` arms) saturates `200k` nodes. Resolving these cleanly requires either Cluster-3 (`W2+W3+E3`, zero `privE` gap) or 2-card / SAT-backed 3-class encoding.

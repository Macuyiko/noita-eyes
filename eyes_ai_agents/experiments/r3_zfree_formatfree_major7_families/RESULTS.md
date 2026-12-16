# `100.0000%` Format-Free (`ZFREE`: `no_adj=False`, `max_wlen=99`, `max_adj_trig=3`) Closure Across `7` Major `2-Class` Families (`N1753`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `K=27` (Space=0, letters=1..26), `cap=200k`, with **ZERO prose-formatting assumptions** (`no_adj=False`, `max_adj_trig=3` allowing consecutive double/triple spaces, and `max_wlen=99` allowing arbitrarily long words / zero-space runs). Directly removes the prose-formatting & no-double-space assumptions from all `7` major new `2-Class` families closed in `N1606` and `N1742`–`N1750`.

## Calibration (Dual Recovery Check)
3/3 mandatory DUAL planted arbitrary-$P_0$ calibrations (planted plaintext containing BOTH consecutive double-spaces `[0, 0]` AND a `15`-letter word) PASSED (`strict=0, zfree=1`):
- `DUAL1 AGL83 (3x+7)`: `strict=0, zfree=1`
- `DUAL2 BANK3_EVEN s=10`: `strict=0, zfree=1`
- `DUAL3 PAR3 (27x3cyc)`: `strict=0, zfree=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ZFREE_AGL83_K27` (all `6,723` non-commuting `AGL(1,83)` `B` $\times 32s$) | 215,136 | 215,136 | **100.00%** | 0 | 0 | 1,156.6s |
| `ZFREE_MOBIUS_DICKSON` (`500` Möbius + `500` Dickson `B` $\times 32s$) | 32,000 | 32,000 | **100.00%** | 0 | 0 | 185.7s |
| `ZFREE_MBANK10_CAT43` (all `10` multi-bank layouts $\times 43$ `CAT43`) | 8,944 | 8,944 | **100.00%** | 0 | 0 | 48.1s |
| `ZFREE_SLIDE16_ROT_K27` (all `1,494` $E_{16} \circ R^s \times 32s$) | 47,808 | 47,808 | **100.00%** | 0 | 0 | 13.4s |
| `ZFREE_TWOGEAR_CAT43` (all `1,056` Two-Gear $U_0 \times 43$ `CAT43`) | 45,408 | 45,408 | **100.00%** | 0 | 0 | 185.9s |
| `ZFREE_PAR_KCYC_CAT43` (all `230` Parallel `k`-Cycle $U_0 \times 43$) | 9,890 | 9,890 | **100.00%** | 0 | 0 | 47.4s |
| `ZFREE_SLIDE_ROT_K27` (all `6,724` `slide(a->b) o R^s` $\times 10s$) | 67,240 | 67,240 | **100.00%** | 0 | 0 | 19.7s |
| **Grand Total** | **426,426** | **426,426** | **100.0000%** | **0** | **0** | **1,674.4s** |

## Scope & Limitations
- Excludes all `426,426/426,426 (100.0000%)` tested format-free (`ZFREE`) rules across `AGL(1,83)`, `Möbius`, `Dickson`, `Multi-Bank`, `Slide16`, `Two-Gear`, `Parallel k-Cycle`, and `N1484 Slide` under Cluster-1 (`K=27`, arbitrary $P_0 \in S_{83}$, up to `3` consecutive spaces and unbounded word length) with `0` CAP.
- `>= 4` consecutive triggers in a single run, `> 3` triggers inside `9`-cell `privE`, `K != 27`, `>= 3`-Class format-free decks, and arbitrary unstructured `B` remain open.

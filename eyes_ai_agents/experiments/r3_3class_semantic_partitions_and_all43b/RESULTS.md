# N1529: Ten Semantic/Keyboard/Scrabble/Phonetic/Math 3-Class Partitions + Complete All-43-$B$ Expansion on `ALPH_HALVES`, `EVEN_ODD`, & `ETAOIN6` (`28,860` Arbitrary-$P_0$ Rules — `99.97%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** Commuting 3-Class XGAK `{Class0 -> R^{s_0}, Class1 -> R^{s_1}, Space -> B}` (`Plain K=27`, arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + W1[63:93)`, bracketed `E1/W1` spaces `d=0,3,8`, `max_wlen=12`, full 83-entry dedup, `6` natural `(s_0, s_1)` relations $\times 26$ base strides $s \in [29..54]$, `cap=500,000`):
  - **Part 1 (10 new 0%-tested partitions $\times$ `TOP8` $B = 12,480$ rules):** `QWERTY_TOPROW`, `QWERTY_HOMEROW`, `QWERTY_BOTROW`, `SCRABBLE_1PT`, `PHON_LIQ_NAS`, `PHON_STOPS`, `PHON_VOICED`, `MOD3_RES0`, `PRIME_IDX`, `ASCEND_DESCEND`.
  - **Part 2 (Remaining 35 catalog $B$ on `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6` = `16,380` rules):** Completes ALL `43/43` catalog $B$ together with `N1527` (`6,708` rules per partition)!
- **Script:** `r3_3class_semantic_partitions_and_all43b.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
Both planted arbitrary-$P_0$ calibrations passed before the sweep:
- `QWERTY_TOPROW` (`s=35/70, FARO_OUT`): `status=1`
- `SCRABBLE_1PT` (`s=35/70, REV`): `status=1`

## Results (`597.1s` wall time)
| Slice | Rules | Exact NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `QWERTY_TOPROW` | 1,248 | 1,247 (99.92%) | 0 | 1 | 61.5s |
| `QWERTY_HOMEROW` | 1,248 | 1,247 (99.92%) | 0 | 1 | 29.4s |
| `QWERTY_BOTROW` | 1,248 | **1,248 (100.00%)** | 0 | **0** | 29.5s |
| `SCRABBLE_1PT` | 1,248 | 1,247 (99.92%) | 0 | 1 | 47.2s |
| `PHON_LIQ_NAS` | 1,248 | **1,248 (100.00%)** | 0 | **0** | 21.7s |
| `PHON_STOPS` | 1,248 | 1,247 (99.92%) | 0 | 1 | 33.3s |
| `PHON_VOICED` | 1,248 | 1,247 (99.92%) | 0 | 1 | 32.6s |
| `MOD3_RES0` | 1,248 | 1,247 (99.92%) | 0 | 1 | 23.3s |
| `PRIME_IDX` | 1,248 | 1,247 (99.92%) | 0 | 1 | 25.7s |
| `ASCEND_DESCEND` | 1,248 | 1,247 (99.92%) | 0 | 1 | 29.4s |
| `REM35_ALPH_HALF` | 5,460 | **5,460 (100.00%)** | 0 | **0** | 76.8s |
| `REM35_EVEN_ODD` | 5,460 | **5,460 (100.00%)** | 0 | **0** | 69.5s |
| `REM35_ETAOIN6` | 5,460 | **5,460 (100.00%)** | 0 | **0** | 117.2s |
| **TOTAL** | **28,860** | **28,852 (99.97%)** | **0** | **8** | **597.1s** |

## Exact Exclusion Scope & Limitations
- **Complete 43/43 Catalog $B$ Exclusion (`N1527` + `N1529`):** `ALPH_HALVES` (`6,708/6,708 = 100.00%`), `EVEN_ODD` (`6,708/6,708 = 100.00%`), and `ETAOIN6` (`6,708/6,708 = 100.00%`) are **100.00% excluded with `0 CAP`** across ALL `43/43` catalog $B \times 6$ natural relations $\times 26$ base strides!
- **All 10 Semantic Partitions:** `12,472/12,480 (99.94%)` exact NO, `0 SAT`, `8 CAP`.
- **UNKNOWN / Outside scope:** `8` `CAP` rules remain UNKNOWN; unbracketed `d=0,3,8`, runs exceeding `max_run`, base strides outside `[29..54]`, uncoupled `(s_0, s_1)` outside the 6 natural relations, `OMIT_PREV`, and arbitrary non-catalog $B$.

# N1527: Bracketed Non-Vowel Commuting 3-Class XGAK (`ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`, `ETAOINSHR9`, `RARE10_COMM16`, `FREQ_TOP5` — `7,486/7,488 = 99.97%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** Commuting 3-Class XGAK `{Class0 -> R^{s_0}, Class1 -> R^{s_1}, Space -> B}` across 6 non-vowel English letter partitions (resolving `N1342` & `N1498`'s high-CAP non-vowel bottleneck via bracketed `E1/W1` word boundaries `d=0,3,8 -> space` + full 83-entry state deduplication + natural run-length bounds, arbitrary $P_0 \in S_{83}$, Plain `K=27`, `max_wlen=12`, `cap=500,000`).
- **Scope:** `6` partitions $\times$ `TOP8` catalog $B \times 6$ natural `(s_0, s_1)` relations (`C1=0, C0=0, C1=2s, C1=-s, C1=s+1, C1=s-1`) $\times 26$ lag-1-safe base strides $s \in [29..54]$ = `7,488` rules:
  1. `ALPH_HALVES` (`A..M` vs `N..Z`, `max_run <= 6` each)
  2. `EVEN_ODD` (`even` vs `odd`, `max_run <= 6` each)
  3. `ETAOIN6` (`{e,t,a,o,i,n}` vs rest 20, `max_run <= 6` each)
  4. `ETAOINSHR9` (`{e,t,a,o,i,n,s,h,r}` vs rest 17, `max_run <= 5/6`)
  5. `RARE10_COMM16` (`{j,q,x,z,k,v,b,p,y,g}` vs rest 16, `max_run <= 7/3`)
  6. `FREQ_TOP5` (`{e,t,a,o,i}` vs rest 21, `max_run <= 6/5`)
- **Script:** `r3_3class_nonvowel_bracketed.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
All 3 planted arbitrary-$P_0$ calibrations passed before the sweep:
- `ALPH_HALVES` (`s=35/70, MONGEAN_0`): `status=1`
- `ETAOIN6` (`s=35/70, MONGEAN_0`): `status=1`
- `RARE10_COMM16` (`s=35/70, MONGEAN_0`): `status=1`

## Results (`148.8s` wall time)
| Partition | Rules | Exact NO | Prior `N1342` NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ALPH_HALVES` | 1,248 | **1,248 (100.00%)** | 14.1% | 0 | **0** | 41.7s |
| `EVEN_ODD` | 1,248 | **1,248 (100.00%)** | 9.9% | 0 | **0** | 16.7s |
| `ETAOIN6` | 1,248 | **1,248 (100.00%)** | 4.7% | 0 | **0** | 21.2s |
| `ETAOINSHR9` | 1,248 | **1,247 (99.92%)** | 3.7% | 0 | 1 | 26.9s |
| `RARE10_COMM16` | 1,248 | **1,247 (99.92%)** | 0% (new) | 0 | 1 | 24.3s |
| `FREQ_TOP5` | 1,248 | **1,248 (100.00%)** | 0% (new) | 0 | **0** | 18.0s |
| **TOTAL** | **7,488** | **7,486 (99.97%)** | — | **0** | **2** | **148.8s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `7,486/7,488 (99.97%)` rules under bracketed `E1/W1` word boundaries (`d=0,3,8 -> space`) and stated run-length bounds (`0 SAT`).
- **UNKNOWN / Outside scope:** `2` `CAP` rules (`1` `ETAOINSHR9`, `1` `RARE10_COMM16`), runs exceeding `max_run`, unbracketed `d=0,3,8`, base strides outside `[29..54]`, non-`TOP8` $B$, and uncoupled `(s_0, s_1)` outside the 6 natural relations.

# N1273: Bigram Vowel-Consonant Transition-Flip R3 Sweep (`VCFLIP_V5` & `VCFLIP_V6Y`, 7,052 Rules)

## 1. Model & Scope
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** Bigram transition-triggered right-action R3 (`K=27`, `P_{t+1} = P_t o B` iff `is_vowel(p_t) != is_vowel(p_{t-1})`, else `P_t o R^s`), with space-pinned `E1/W1` diff boundaries (`d=0, 3, 8 => slot 0`, class `0`), both initial `cls[24] in {0, 1}`, full 4-map (`H5 + W1S + H1 + H6`) + strict 1-to-1 slot distinctness + `W1[63:93)` replay (`300k` node cap, `scratch/r3_bigram_transition_numba.py`).
- **Calibration:** Planted arbitrary-`P_0` `VCFLIP_V5` (`R35 + MONGEAN_0`) recovered `status=1` (`13,841` nodes, `121` leaves, `22.34s`).
- **Scope:** All `43` catalog `B` × `82` strides = `3,526` rules per vowel set (`7,052` rules total).

## 2. Results (`245.5s` total, 24-thread Numba)
| Variant | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `VCFLIP_V5` (`{a,e,i,o,u}`) | 3,526 | 3,512 | 0 | 14 | 126.44s |
| `VCFLIP_V6Y` (`{a,e,i,o,u,y}`) | 3,526 | 3,507 | 0 | 19 | 119.02s |
| **Total** | **7,052** | **7,019** | **0** | **33** | **245.5s** |

- **Zero SAT** across all `7,052` bigram vowel-consonant transition-flip rules.

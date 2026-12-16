# N1523: Non-Alphabetical Letter Orders (`VOWELS_FIRST`, `VOWELS_LAST`, `QWERTY`, `ETAOIN`, `REV_ALPHA`, `ASCII_32_UPP`) in Commuting 3-Class Vowel/Consonant XGAK (`23,616` Arbitrary-$P_0$ Rules — `99.84%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** Commuting 3-Class XGAK `{Consonants -> R^{s_c}, Vowels -> R^{s_v}, Space -> B}` with **non-alphabetical letter orderings** (which change which slots trigger $R^{s_v}$ vs $R^{s_c}$ and were 0%-tested in `N1311/N1319/N1520`!).
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + W1[63:93)`, arbitrary $P_0 \in S_{83}$, bracketed `E1/W1` spaces `d=0,3,8`, `vr<=3, cr<=5, max_wlen=12, cap=300,000`).
- **6 Layouts $\times$ `TOP8` $B \times 6$ natural `(s_c, s_v)` relations (`V=0, C=0, V=2s, V=-s, V=s+1, V=s-1`) $\times 82$ strides = `23,616` rules:**
  1. `VOWELS_FIRST`: `" aeioubcdfghjklmnpqrstvwxyz"` (`V=[1..5]`, `C=[6..26]`)
  2. `VOWELS_LAST`: `" bcdfghjklmnpqrstvwxyzaeiou"` (`C=[1..21]`, `V=[22..26]`)
  3. `QWERTY_ORDER`: `" qwertyuiopasdfghjklzxcvbnm"` (`V={3,7,8,9,11}`)
  4. `ETAOIN_ORDER`: `" etaoinshrdlcumwfgypbvkjxqz"` (`V={1,3,4,5,14}`)
  5. `REV_ALPHA_ZA`: `" zyxwvutsrqponmlkjihgfedcba"` (`V={6,12,18,22,26}`)
  6. `ASCII_32_UPP`: exact `ch - 32` (`SP={0}`, `A..Z=[33..58]`, `V={33,37,41,47,53}`)
- **Script:** `r3_3class_nonalpha_orders_qwerty_ascii.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
All 3 planted arbitrary-$P_0$ calibrations passed before the sweep:
- `VOWELS_FIRST` (`s=35/70, MONGEAN_0`): `status=1` (`4,953` nodes)
- `QWERTY_ORDER` (`s=35/70, MONGEAN_0`): `status=1` (`147,872` nodes)
- `ASCII_32_UPP` (`s=35/70, FARO_OUT`): `status=1` (`10,367` nodes)

## Results (`258.8s` wall time)
| Layout | Rules | Exact NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `VOWELS_FIRST` | 3,936 | **3,936 (100.00%)** | 0 | **0** | 49.5s |
| `VOWELS_LAST` | 3,936 | 3,928 (99.80%) | 0 | 8 | 38.3s |
| `QWERTY_ORDER` | 3,936 | 3,935 (99.97%) | 0 | 1 | 47.1s |
| `ETAOIN_ORDER` | 3,936 | 3,933 (99.92%) | 0 | 3 | 43.6s |
| `REV_ALPHA_ZA` | 3,936 | 3,922 (99.64%) | 0 | 14 | 42.0s |
| `ASCII_32_UPP` | 3,936 | 3,924 (99.70%) | 0 | 12 | 38.3s |
| **TOTAL** | **23,616** | **23,578 (99.84%)** | **0** | **38** | **258.8s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `23,578/23,616 (99.84%)` rules (`0 SAT`, `100.00%` on `VOWELS_FIRST`).
- **UNKNOWN / Outside scope:** `38` `CAP` rules remain UNKNOWN; non-`TOP8` $B$, uncoupled `(s_c, s_v)` outside the 6 natural relations, `OMIT_PREV`, and arbitrary scrambled 26-letter orders outside these 6 layouts.

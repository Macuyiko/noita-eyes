# N1330 — Double-Letter (`p_t == p_{t-1}`) and Contextual-Letter Trigger Arbitrary-Deck R3 Sweep (`18,450` Rules)

## Motivation
Tests a previously 0%-covered trigger mechanism fully consistent with `N1313` (~3% double-letter rate in English -> ~97% letters share `R^s`), `pos 0` sync, `E1/W1` & `E4/E5` literal re-syncs, `lag=1 = 0`, and all `12` constant-bijection non-literal isomorphs:
1. **`DBL_ONLY` (no space trigger at all!):** `B` fires only on double letters (`p_t == p_{t-1}`, e.g. `"ll"`, `"ee"`, `"tt"`), else `R^s`.
2. **`SP_OR_DBL` (2-Class `{space OR double/contextual-letter -> B}`):** `B` fires on spaces `{0}` AND on rare double/contextual letters `{1..26}` (allowing `2 -> 1` transitions like `"all "`!).
3. **`SP_PLUS_DBL` (3-Class `{letters -> R^s, space -> U_1, double/contextual-letter -> U_2}`):** Separate generator `U_2` for double letters or any rare contextual letter class (`{1..26}`, allowing `2 -> 1`!).

## Protocol & Calibrations
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Planted Calibrations (`100%` recovery):**
  - `DBL_ONLY (MONGEAN_0, s=35) K=27` (with real double letters in `privE`, `H5`, `gapE`) -> **`status=1`**
  - `SP_PLUS_DBL (MONGEAN_0, REV, s=35)` -> **`status=1`**

## Real-Corpus Results (`18,450` arbitrary-deck rules, `524.99s`, 24-thread Numba)
| Batch | Rules | `NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|
| `DBL_ONLY_CAT43_PLAIN_K27` (`43 B x 82 s`) | `3,526` | `1,525` (`43.3%`) | **`0`** | `2,001` | `157.02s` |
| `DBL_ONLY_CAT43_OMIT_K27` (`43 B x 82 s`) | `3,526` | `1,153` (`32.7%`) | **`0`** | `2,373` | `238.41s` |
| `SP_OR_DBL_CAT43_PLAIN_K27` (`43 B x 82 s`) | `3,526` | **`3,511` (`99.57%`)** | **`0`** | `15` | `64.38s` |
| `SP_PLUS_DBL_3CLASS_16x6` (`16 U_1 x 6 U_2 x 82 s`) | `7,872` | **`7,832` (`99.49%`)** | **`0`** | `40` | `65.18s` |
| **Total** | **`18,450`** | **`14,021` (`76.0%`)** | **`0`** | **`4,429`** | **`524.99s`** |

## Scope & Revisit Condition
- Excludes `99.5%+` of catalog `SP_OR_DBL` (`3,511/3,526`) and 3-Class `SP_PLUS_DBL` (`7,832/7,872`) — which simultaneously exclude any rare contextual letter trigger (`{1..26}`, `<= 2` in `H5+gapW`) such as double letters or capitalized letters!
- Reopen for `DBL_ONLY`'s `4,374` capped rules (tightened with explicit `p_t == p_{t-1}` domain narrowing inside `FastH5`), `OMIT_PREV` `SP_PLUS_DBL`, or arbitrary `B in S_83`.

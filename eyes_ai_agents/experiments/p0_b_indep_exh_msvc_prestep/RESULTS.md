# N1325 — 100% Exhaustive `2^32` `MSVC rand()` / Petri `CFastRandom` PRE-STEP `B`-Independent `P_0` Screen (`8.59B` Decks)

## Motivation
Paired with `N1323` (`100%` exhaustive `PM16807` PRE-STEP), this closes the **PRE-STEP ("step first, emit second")** blind spot across **100.0000% of the entire `2^32` state space** of `MSVC rand()` / Petri's `CFastRandom` (`state = state * 214013 + 2531011`, `out = (state >> 16) & 0x7FFF`) for BOTH backward and forward Fisher-Yates shuffles, completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`).

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** PRE-STEP right-action `P_{t+1} = P_t o R^s`, `c_t = P_{t+1}(p_t)` evaluated strictly on pre-space letters `pos 1..4` (zero space ciphertext symbols required; covers Plain & exact `OMIT_PREV`, both `SP`-before-`a..z` and `a..z`-before-`SP`, all `82` strides, and `shift_t0 in {0, 1}`).
- **Planted Calibration:** `MSVC_BWD PRE-STEP` (`state = 3777666555`) -> **`found=True`**.

## Real-Corpus Results (`8,589,934,592` decks, `744.33s`, 24-thread Numba)
| Engine (100% Exhaustive `2^32`) | Decks | Raw Hits | `harc <= 16` | Coherent Openings | Time |
|---|---:|---:|---:|---:|---:|
| `MSVC_BWD_PRE` (`2^32` states) | `4,294,967,296` | `70` | `0` | **`0`** | `457.56s` |
| `MSVC_FWD_PRE` (`2^32` states) | `4,294,967,296` | `88` | `2` | **`0`** | `286.77s` |
| **Total** | **`8,589,934,592`** | **`158`** | **`2`** | **`0`** | **`744.33s`** |

- Both `harc=16` hits (`st=1996854809` and MSB-twin `st=4144338457`, `s=42`) decode to out-of-alphabet noise (`E1=any[75]b`, `W2=anot[82]`) -> **`0` coherent openings**.

## Scope & Revisit Condition
- Exhaustively excludes `100%` of `2^32` `MSVC rand()` / `CFastRandom` BWD & FWD Fisher-Yates `P_0` decks under PRE-STEP (`U_0 = R^s`, Plain & exact `OMIT_PREV`, contiguous `a..z` + `SP`) for ANY arbitrary unknown `B in S_83`.
- Reopen only for non-`R^s` ordinary step `U_0`, non-contiguous/scattered inner alphabet `S`, or PRNG engines outside `PM16807` and `MSVC rand()`.

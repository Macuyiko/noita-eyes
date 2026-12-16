# N1329 — 100% Exhaustive `2^31 - 2` Petri `PM16807` All-83-Offset & `ASCII-32` `B`-Independent `P_0` Screen (`4.295B` Decks / `356.5B` Deck-Offsets)

## Motivation
Closes the remaining `B`-independent `P_0` blind spots on Petri Purho's signature Noita PRNG (`PM16807` float-floor, `seed = (seed * 16807) % 2147483647`): `N1283` and `N1294` exhausted `100%` of `2^31 - 2` ONLY for `off = 0` (`SP=0, a..z=1..26` and `a..z=0..25, SP=26`). Here we exhaust **100.0000% of `2^31 - 2`** (both BWD & FWD = `4,294,967,292` decks) across **ALL `83` contiguous alphabet offsets / `U_digit = R^c` shifts (`c in 0..82`)** (`356.5 BILLION` effective `(deck, offset)` pairs) PLUS exact **`ASCII-32` (`SP=0, 'A'..'Z'=33..58`, gap `G=33`)**, completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`).

## Protocol & Calibrations
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Planted Calibrations (`100%` recovery):**
  - `PM16807_BWD ALL83 off=11 U_digit=R^47` -> **`found=True`**
  - `PM16807_BWD ASCII32 G=33 C=19` -> **`found=True`**

## Real-Corpus Results (`4,294,967,292` decks = `356.5B` deck-offsets, `407.24s`, 24-thread Numba)
| Engine (100% Exhaustive `2^31 - 2`) | Decks | Raw Hits | `harc <= 16` | Coherent Openings | Time |
|---|---:|---:|---:|---:|---:|
| `PM16807_BWD_ALL83_A32` | `2,147,483,646` | `9,238` | `3` | **`0`** | `224.48s` |
| `PM16807_FWD_ALL83_A32` | `2,147,483,646` | `9,241` | `4` | **`0`** | `182.76s` |
| **Total** | **`4,294,967,292`** | **`18,479`** | **`7`** | **`0`** | **`407.24s`** |

- All `7` `harc <= 16` hits (`E1='and [78]'/W2='an [63]e'`, `'end [16]'/'en [52]y'`, `'ask [43]'/'as us'`, `'se [54][3]'/'see k'`, `'he [39][10]'/'her q'`, `'on [73][52]'/'one [46]'`, `'se [25]b'/'sen [26]'`) decode to out-of-alphabet noise -> **`0` coherent openings**.

## Scope & Revisit Condition
- Exhaustively excludes `100%` of `2^31 - 2` `PM16807` float-floor BWD & FWD `P_0` decks across all `83` offsets (`U_digit = R^c`) and exact `ASCII-32` (`G=33`) under `U_0 = R^s` (Plain) for ANY arbitrary unknown `B in S_83`.
- Reopen only if `pos 2` is a trigger (`"1. "` opening -> tested independently via mechanism-agnostic `pos 0` `harc <= 9`), non-`R^s` `U_0`, or `OMIT_PREV` all-83-offset.

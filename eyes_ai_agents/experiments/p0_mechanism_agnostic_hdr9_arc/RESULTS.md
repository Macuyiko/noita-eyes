# N1331 — 100% Mechanism-Agnostic `pos 0` Header-Arc (`harc <= 9`) `P_0` Screen (`18.46B` Decks)

## Motivation
Directly closes the **`"1. "` / `"2. "` / ... / `"9. "` opening blind spot** (where `pos 2 = ' '` triggers `B`, blinding all prior `pos 1..5` `B`-independent `P_0` screens!). Because `pos 0` (`9` distinct panel headers `{50, 80, 36, 76, 63, 34, 27, 77, 33}`) is encrypted directly by `P_0` **before** any `B` fires, ANY cipher where `pos 0` represents 9 consecutive digits `'1'..'9'` (at ANY offset `0..82`, in ANY panel order, under ANY mechanism after `pos 0`: Plain, `OMIT_PREV`, `"1. "`, double spaces, non-`R^s` `U_0`, or non-XGAK!) MUST satisfy `header_arc(P_0^{-1}, hdr9) == 8` (`1 in 3.99B` random rate) or `9` (`1 in 399M` if 1 digit skipped in `'0'..'9'`).

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Planted Calibration:** `PM16807 BWD seed=987654321` with `pos 0 = '1'..'9'` at `ASCII-32` offset `17..25` and arbitrary `B` at `pos 2` -> **`found=True (harc=8)`**.

## Real-Corpus Results (`18,458,284,484` decks, `357.6s`, 24-thread Numba)
| Engine | Scope | `harc == 8` | `harc == 9` | Coherent `P_0` | Time |
|---|---|---:|---:|---:|---:|
| `EXH_PM_FLR_BWD` (`PM16807` floor BWD) | `100%` `2^31 - 2` (`2.147B`) | **`0`** | `3` | **`0`** | `47.97s` |
| `EXH_PM_FLR_FWD` (`PM16807` floor FWD) | `100%` `2^31 - 2` (`2.147B`) | **`0`** | `7` | **`0`** | `44.80s` |
| `EXH_PM_MOD_BWD` (`PM16807` mod BWD) | `100%` `2^31 - 2` (`2.147B`) | **`0`** | `3` | **`0`** | `46.08s` |
| `EXH_PM_MOD_FWD` (`PM16807` mod FWD) | `100%` `2^31 - 2` (`2.147B`) | **`0`** | `5` | **`0`** | `43.32s` |
| `EXH_MSVC_BWD` (`MSVC rand()` BWD) | `100%` `2^32` (`4.295B`) | `2` (`1` uniq*) | `6` (`3` uniq*) | **`0`** | `59.10s` |
| `EXH_MSVC_FWD` (`MSVC rand()` FWD) | `100%` `2^32` (`4.295B`) | `2` (`1` uniq*) | `6` (`3` uniq*) | **`0`** | `51.17s` |
| `LUAJIT_21` (BWD & FWD) | `159.8M` × 2 (`319.6M`) | **`0`** | `1` | **`0`** | `5.56s` |
| `MT19937_64` (BWD & FWD) | `159.8M` × 2 (`319.6M`) | **`0`** | `3` | **`0`** | `13.83s` |
| Exact C++ STL `std::shuffle` (`MSVC/Clang/GCC`, 4 modes) | `159.8M` × 4 (`639.3M`) | **`0`** | `4` | **`0`** | `46.78s` |
| **Total** | **`18,458,284,484` decks** | **`4` (`2` uniq)** | **`38`** | **`0`** | **`357.6s`** |

- `*` MSVC LCG MSB-twins (`sd ^ 2^31`) produce identical decks. Observed counts (`2` unique `harc == 8` across `14.17B` unique decks vs Poisson mean `3.55`; `32` unique `harc == 9` vs Poisson mean `35.5`) match exact uniform-random expectation.
- Both unique `harc == 8` hits (`MSVC_BWD 1560523131` and `MSVC_FWD 2117327606`) were inspected directly across all `82` strides (`pos 1..5` min span `34..41`, random) and all `43 B x 82 s` under `pos 2 = B` (`"1. "` opening, scrambled digit permutations, random `pos 1..2` diffs) -> **`0` coherent keys**.

## Scope & Revisit Condition
- **100% mechanism-agnostically** proves that across all `8.59B` Petri `PM16807` (floor & mod, BWD/FWD) decks, **zero (`0`)** decks map the 9 `pos 0` headers to any 9 consecutive slots `0..82` — independent of `B`, `U_0`, `"1. "`, double spaces, language, or cipher family!
- Reopen only if `pos 0` does NOT represent contiguous digits `'1'..'9'` in `P_0`, if `P_0` is not from these PRNGs/ranges, or if `P_0` is stepped by a header-dependent transform before emitting `pos 0`.

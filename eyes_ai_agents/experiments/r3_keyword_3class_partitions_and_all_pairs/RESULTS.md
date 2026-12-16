# N1569: `108` New Unknown-Partition `3-Class` XGAK Letter Partitions (Noita/Hermetic Keywords, All `26` Single-Letter Classes, & Typographic/Morse/Math/Keyboard Splits)

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Motivation:** Directly addresses the community `n-Class XGAK` unknown-partition question across `108` genuinely `0%`-tested letter partitions (`Space->B, Class1->R^{s1}, Class0->R^{s0}`, `K=27`, `TOP8 B x 6 rels x 10 core strides [27,29,30,35,41,42,48,53,54,56] = 480` rules per partition, unrestricted consecutive-class runs `<=12` within `max_wlen=12`, bracketed `d=0,3,8`, `cap=300,000`):
  1. **Part 1 (`KW_NOITA_HERM_3C`, `65` unique keyword-letter subsets):** `Class 1 = unique letters in keyword` across Noita/Finnish/Hermetic/Alchemical keywords (`noita, eyes, alchemy, hermes, emerald, tablet, solve, coagula, solvecoagula, sampo, cauldron, finland, suomi, petri, petripurho, arvi, olli, nolla, nollagames, magic, truth, wisdom, knowledge, light, dark, east, west, gold, greatwork, spirit, soul, mind, secret, message, cipher, shuffle, hiisi, kalevala, kolmisilma, mina, twin, sun, moon, star, fire, water, earth, air, aether, void, orbs, wand, spell, fungus, shift, realm, above, below, asabovesobelow, eye, seek, find, three, nine, seven, trismegistus` -> `65` unique non-complementary subsets, `31,200` rules).
  2. **Part 2 (`SINGLE_LETTER_26_3C`, all `26` single-letter special classes):** `Class 1 = {ch}` for `'a'..'z'`, `Class 0 = remaining 25` (`12,480` rules).
  3. **Part 3 (`STRUCT_TYPO_MORSE_3C`, `17` structural partitions):** Ascenders, descenders, symmetric, curved, straight, Morse-short (`<=2`), Morse-dot-start, prime-index, Fibonacci-index, square-index, `mod 3/4/5 == 0`, QWERTY left-hand, top/home/bottom rows (`8,160` rules).
- **Script:** `r3_keyword_3class_partitions_and_all_pairs.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`3/3` PASS)
- `CALIB KW=NOITA M0`: `status=1`
- `CALIB SINGLE='e' FO`: `status=1`
- `CALIB PRIME_IDX M0`: `status=1`

## Results (`51,840` rules, `773.9s`)
| Group | Partitions | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `KW_NOITA_HERM_3C` | 65 | 31,200 | 31,053 | 99.53% | 0 | 147 | 550.3s |
| `SINGLE_LETTER_26_3C` | 26 | 12,480 | 12,480 | 100.00% | 0 | 0 | 60.7s |
| `STRUCT_TYPO_MORSE_3C` | 17 | 8,160 | 7,975 | 97.73% | 0 | 185 | 135.2s |
| **TOTAL** | **108** | **51,840** | **51,508** | **99.3596%** | **0** | **332** | **773.9s** |

## Scope & Interpretation
- **Observed:** `51,508/51,840` (`99.3596%`) exact `NO`, `0` `SAT`, `332` `CAP` (`UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.00%` of all `26` single-letter special `3-Class` partitions (`12,480/12,480`), `99.53%` of all `65` Noita/Finnish/Hermetic keyword-defined `3-Class` partitions (`31,053/31,200`), and `97.73%` of all `17` typographic/Morse/mathematical/keyboard `3-Class` partitions (`7,975/8,160`) across `TOP8 B x 6 rels x 10 core strides`.
- **Revisit conditions:** Arbitrary unknown `3-Class` partitions outside these `108`, unbracketed `d=0,3,8`, non-catalog `B`, or higher caps on the `332` `CAP`s.

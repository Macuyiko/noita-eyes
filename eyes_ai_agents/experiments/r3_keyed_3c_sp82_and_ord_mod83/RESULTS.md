# N1575 — `22` Non-Alphabetical / Keyed-Alphabet `3-Class` Vowel Orderings (`29,568/29,568 = 100%` NO) & Space-at-Deck-End (`j_sp=82`) / `ord(c)-64,96 mod 83` (`159,264/159,264 = 100%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `no_adj=True`.
  - **Part 1 — Non-Alphabetical / Keyed-Alphabet `3-Class` Vowels (`S_inner` blind spot):** `22` distinct non-alphabetical inner orderings moving `{a,e,i,o,u}` out of `{1,5,9,15,21}` (`REV_ALPH`, `QWERTY`, `DVORAK`, `COLEMAK`, `AZERTY`, `ETAOIN_ENG`, `AITNES_FIN`, `VOWELS_FIRST`, `VOWELS_LAST`, plus `13` Noita/Finnish/Hermetic keyed Playfair/Caesar alphabets: `NOITA`, `SAMPO`, `HIISI`, `KALEVALA`, `ALCHEMIST`, `EMERALD`, `HERMES`, `TABLET`, `TRISMEGISTUS`, `KOLMISILMA`, `SILMA`, `UKKO`, `EYES`) x `TOP8 B` x `6 rels` x `28s [29..54]U{27,56}` (`29,568` rules, bracketed `d=0,3,8`, `max_wlen=12`, `cap=400k`).
  - **Part 2 — Space-at-Deck-End (`SP={82}, ORD=[0..25]`) & Mod-83 ASCII Shifts (`ord(c)-64 mod 83 -> SP={51}, ORD=[1..26]`; `ord(c)-96 mod 83 -> SP={19}, ORD=[1..26]`):** Strictly distinct from `SP={0}` because `B` does not commute with `R^{82}`, `R^{51}`, or `R^{19}`. Swept across `ALL 3,577 B` (`SP82 Plain`) and `280 B` (`SP82 PRE-STEP`, `SP82 UNB0 max_wlen=0`, `ORD64_SP51 Plain & PRE-STEP`, `ORD96_SP19 Plain`) x `32s [26..57]` (`159,264` rules, `cap=150k`).
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 QWERTY 3C Vowels FO]`: `status=1`
  - `[CALIB2 SP82 Plain LJ42    ]`: `status=1`
  - `[CALIB3 ORD64_SP51 PRE FO  ]`: `status=1`

## Results (`1,015.1s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `KEYED_3C_VOWELS_22` | 29,568 | 29,568 | 100.00% | 0 | 0 | 477.7s |
| `SP82_ALL3577_PLAIN` | 114,464 | 114,464 | 100.00% | 0 | 0 | 377.4s |
| `SP82_280B_PRE` | 8,960 | 8,960 | 100.00% | 0 | 0 | 21.3s |
| `SP82_280B_UNB0` | 8,960 | 8,960 | 100.00% | 0 | 0 | 0.2s |
| `ORD64_SP51_280B` | 8,960 | 8,960 | 100.00% | 0 | 0 | 20.6s |
| `ORD64_SP51_PRE` | 8,960 | 8,960 | 100.00% | 0 | 0 | 15.2s |
| `ORD96_SP19_280B` | 8,960 | 8,960 | 100.00% | 0 | 0 | 21.8s |
| **TOTAL** | **188,832** | **188,832** | **100.0000%** | **0** | **0** | **1,015.1s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `22` non-alphabetical / keyed-alphabet `3-Class` vowel slot orderings (`29,568/29,568`) and all `159,264` `SP={82}` / `ORD64_SP51` / `ORD96_SP19` rules.
- Unbracketed `d=0,3,8` keyed `3-Class`, non-`TOP8` keyed `3-Class`, and arbitrary unstructured `B` remain outside scope.

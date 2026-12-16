# Wave 5 E1-Anagram-Sound 3-Class Reopening: All `108` Unknown-Partition Splits (`KW65`, `SINGLE26`, `STRUCT17`), `177` 2D Grid/Spiral `B`s, and `221` Base-5/`F_83`/Bitwise `B`s (`N1603`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Wave 5 of the E1-anagram-sound reopening of commuting 3-Class XGAK (Exact Prime-83 Multiset-Anagram Union at `privW` and `d=4..7`, exact arbitrary-`P_0 in S_83` Cluster-1 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`, `6 rels x 10 core s`, `cap=300k`):
  1. **All `108` Unknown-Partition 3-Class Splits (`N1569` reopening, `TOP8 B`, `r0_max=12, r1_max=12`)**:
     - `ANAG_KW65_3C`: `65` unique Noita/Finnish/Hermetic keyword-letter subsets (`31,200` rules).
     - `ANAG_SINGLE26_3C`: all `26` single-letter special classes `'a'..'z'` (`12,480` rules).
     - `ANAG_STRUCT17_3C`: `17` typographic/Morse/math/keyboard splits (`8,160` rules).
  2. **All `177` Core 2D Grid/Snake/Spiral/Diagonal `B`s (`N1586` reopening, `VOWELS_5`)**: `10,620` rules.
  3. **All `221` Core Base-5/`F_83`/Bitwise `B`s (`N1587` reopening, `VOWELS_5`)**: `13,260` rules.

## Mandatory Planted Calibrations (`2/2` PASS)
1. `CALIB1 KW='noita' ANAG`: `status=1` (recovers planted keyword partition `"noita"` with anagrammed `E1/W1`, arbitrary `P_0`).
2. `CALIB2 BASE5/F83 3C ANAG`: `status=1` (recovers planted algebraic `F_83` `B` with anagrammed `E1/W1`, arbitrary `P_0`; verified `2D=177, ALG=221` unique `B`s).

## Results (`2511.8s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ANAG_KW65_3C` | `31,200` | `28,818` | `92.37%` | `0` | `2,382` | `1197.3s` |
| `ANAG_SINGLE26_3C` | `12,480` | `12,480` | `100.00%` | `0` | `0` | `200.1s` |
| `ANAG_STRUCT17_3C` | `8,160` | `7,003` | `85.82%` | `0` | `1,157` | `384.5s` |
| `ANAG_2D_GRID_177_V5` | `10,620` | `9,414` | `88.64%` | `0` | `1,206` | `276.5s` |
| `ANAG_BASE5_F83_221_V5` | `13,260` | `12,332` | `93.00%` | `0` | `928` | `406.6s` |
| **Grand Total** | **`75,720`** | **`70,047`** | **`92.5079%`** | **`0`** | **`5,673`** | **`2511.8s`** |

## Scope & Revisit Conditions
- `5,673` capped rules remain strictly `UNKNOWN` (not excluded).
- Higher caps on capped rules, unbracketed `d=0,3,8`, arbitrary unknown 3-Class partitions outside these `108`, non-`V5` 2D/Base-5/`F_83` 3-Class, and arbitrary unstructured `B in S_83` are outside this scope.

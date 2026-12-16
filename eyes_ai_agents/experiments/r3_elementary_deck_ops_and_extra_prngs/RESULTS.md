# N1565: Elementary Single-Move Deck Ops (`slide`, `reverse`, `pkt_cut`, `faro_cut`, `pile_deal`) & Extra Language/Crypto PRNGs (`883,948` rules)

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, `2-Class` XGAK (`K=27`, all `32` zero-repeat strides `[26..57]`, plus `OMIT_PREV K=27` on `faro_cut`/`pile_deal`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`, `cap=150,000` / `300,000` OMIT):
  1. **Part 1 — ALL Elementary Single-Move Physical/Array-Slice Deck Operations (Pull `B` & Scatter `B^{-1}`, deduplicated non-cyclic):**
     - All `83*82` Single-Card Slides `slide(a -> b)` (`6,722` unique `B`, incl. all MTF/MTB moves)
     - All `C(83,2)` Contiguous Sub-Deck Reversals `reverse(a..b)` (`3,321` unique `B`)
     - All `C(83,2)` Packet-To-Top & Packet-To-Bottom Cuts `pkt_top(a,b)` / `pkt_bot(a,b)` (`6,320` unique `B`)
     - All `82*2` Asymmetric-Cut Faro Shuffles `faro_cut(1..82)` & all `40*4` Multi-Pile Deals `pile_deal(2..41)` (`626` unique `B`, in BOTH Plain `K=27` AND `OMIT_PREV K=27`!)
  2. **Part 2 — Untested Language / Engine PRNGs & Hash-CTRs (`10,204` unique `B`, Pull & Scatter):**
     - Exact .NET `C# System.Random` (Knuth subtractive), `V8/JS xorshift128+`, `MSVCRT / Lua 5.1 Win`, `Numerical Recipes LCG`, `Borland C++ LCG`, `Knuth MMIX64 LCG` (seeds `0..200`, constants, `FNV1a/DJB2` of 80 keywords, BWD & FWD FY), plus `MD5-CTR` & `SHA512-CTR` on 80 keywords (3 cases, BWD & FWD).
- **Script:** `r3_elementary_deck_ops_and_extra_prngs.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`3/3` PASS)
- `CALIB SLIDE 0->41 s27`: `status=1`
- `CALIB REV_SLICE 10..60`: `status=1`
- `CALIB CSHARP_RAND 42 s41`: `status=1`

## Results (`883,948` rules, `416.2s`)
| Group | Unique `B` | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ELEM_SLIDE_ALL_32S` | 6,722 | 215,104 | 215,104 | 100.00% | 0 | 0 | 41.8s |
| `ELEM_REVSLICE_32S` | 3,321 | 106,272 | 106,272 | 100.00% | 0 | 0 | 18.5s |
| `ELEM_PKTCUT_32S` | 6,320 | 202,240 | 202,240 | 100.00% | 0 | 0 | 48.2s |
| `ELEM_FAROCUT_PILE_32S` | 626 | 20,032 | 20,032 | 100.00% | 0 | 0 | 12.4s |
| `ELEM_FAROCUT_PILE_OMIT` | 626 | 13,772 | 13,772 | 100.00% | 0 | 0 | 22.2s |
| `EXTRA_LANG_PRNG_32S` | 10,204 | 326,528 | 326,528 | 100.00% | 0 | 0 | 255.3s |
| **TOTAL** | **27,193** | **883,948** | **883,948** | **100.0000%** | **0** | **0** | **416.2s** |

## Scope & Interpretation
- **Observed:** `883,948/883,948` (`100.0000%`) exact `NO`, `0` `SAT`, `0` `CAP`.
- **Exact exclusions within scope:** All `27,193` unique elementary single-move deck operations (`slide`, `reverse`, `pkt_cut`, `faro_cut`, `pile_deal`) and extra language/crypto PRNG `B`s (`C# System.Random`, `V8 xorshift128+`, `MSVCRT`/`NR`/`Borland`/`MMIX64` LCGs, `MD5-CTR`, `SHA512-CTR`) in `2-Class` Plain `K=27` (`[26..57]`), plus `faro_cut`/`pile_deal` in `OMIT_PREV K=27`.
- **Revisit conditions:** Arbitrary unstructured `B`, `>=3`-class models, or non-cyclic `U_0`.

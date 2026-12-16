# N1570: Always-Rotate + Extra-Shuffle-on-Space (`U_sp = R^s o B` & `B o R^s`) Across `2-Class` Extended Modes & `3-Class` (`300,768` rules)

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Motivation:** Tests the natural 3-line programmer idiom where every step rotates by `R^s` AND Space additionally applies `B` (`U_sp = R^s o B` or `B o R^s`), extending `N1556` (which only checked `CAT43` Plain `K=27`) to `NONCAT237`, `PRNG10`, `OMIT_PREV`, `PRE-STEP`, Finnish `K=29`, Unbounded `max_wlen=0`, and `3-Class`.
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12` except `UNB0` `max_wlen=0`):
  1. **Part 1 (`2-Class` Plain `K=27`, `32s`, BOTH `R^s o B` & `B o R^s`):** `NONCAT237` (`15,168`) + `PRNG10` (`3,297` `B`: Noita LuaJIT 2.1 + 9 modern engines: `211,008`).
  2. **Part 2 (`2-Class` Extended Modes on `CAT43 + NONCAT237 = 280 B`, BOTH `R^s o B` & `B o R^s`):** `OMIT_PREV K=27` (`12,320`), Finnish `K=29` (`15,680`), Unbounded `max_wlen=0` (`17,920`), `PRE-STEP K=27` (`17,920`).
  3. **Part 3 (`3-Class` `VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`, bracketed `d=0,3,8`, `cap=300,000`):** `TOP8 B x 6 rels x 28s x BOTH (R^{sc} o B & B o R^{sc})` (`10,752` rules).
- **Script:** `r3_always_rot_plus_space_b_all_modes.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`4/4` PASS)
- `CALIB1 R^s o B PRNG Plain`: `status=1`
- `CALIB2 B o R^s M0 OMIT` (`REV o R^{31}`): `status=1`
- `CALIB3 R^s o B FO PRESTEP`: `status=1`
- `CALIB4 3C V5 R^sc o B M0`: `status=1`

## Results (`300,768` rules, `344.1s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ALWROT_NC237_K27` | 15,168 | 15,168 | 100.00% | 0 | 0 | 19.0s |
| `ALWROT_PRNG10_K27` | 211,008 | 211,008 | 100.00% | 0 | 0 | 77.7s |
| `ALWROT_280B_OMIT` | 12,320 | 12,320 | 100.00% | 0 | 0 | 11.3s |
| `ALWROT_280B_FIN29` | 15,680 | 15,680 | 100.00% | 0 | 0 | 6.7s |
| `ALWROT_280B_UNB0` | 17,920 | 17,920 | 100.00% | 0 | 0 | 6.1s |
| `ALWROT_280B_PRESTEP` | 17,920 | 17,920 | 100.00% | 0 | 0 | 26.9s |
| `3C_ALWROT_V5` | 2,688 | 2,688 | 100.00% | 0 | 0 | 30.9s |
| `3C_ALWROT_ALPH` | 2,688 | 2,682 | 99.78% | 0 | 6 | 34.2s |
| `3C_ALWROT_EVEN` | 2,688 | 2,688 | 100.00% | 0 | 0 | 32.4s |
| `3C_ALWROT_ETAO` | 2,688 | 2,683 | 99.81% | 0 | 5 | 39.6s |
| **TOTAL** | **300,768** | **300,757** | **99.9963%** | **0** | **11** | **344.1s** |

## Scope & Interpretation
- **Observed:** `300,757/300,768` (`99.9963%`) exact `NO`, `0` `SAT`, `11` `CAP` (`UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.0000%` of all `290,016` `2-Class` `U_sp in {R^s o B, B o R^s}` rules across `NONCAT237`, `PRNG10`, `OMIT_PREV`, Finnish `K=29`, Unbounded `max_wlen=0`, and `PRE-STEP`, plus `10,741/10,752` (`99.90%`) in `3-Class` (`V5`, `ALPH`, `EVEN`, `ETAO`).
- **Revisit conditions:** Arbitrary unstructured `B`, unbracketed `3-Class`, or remaining `11` `CAP` rules.

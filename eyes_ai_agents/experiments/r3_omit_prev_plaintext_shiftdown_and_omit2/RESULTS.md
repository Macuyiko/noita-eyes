# N1568: `OMIT_PREV_PLAINTEXT` (Shift-Down `-1`, Closing the `'a'`-After-Space Blind Spot) & `OMIT_LAST_2_OUTPUT`

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Motivation:** All prior `OMIT_PREV` sweeps modeled `OMIT_PREV_OUTPUT` (skipping the previous *emitted card* `c_{t-1}` from the 83-card deck, shifting UP by `+1`: `ORD=[1..K]`, `TRIG={0,1}`). Under `OMIT_PREV_PLAINTEXT` (skipping `p_{t-1}` from the `K`-symbol plaintext alphabet `[0..K-1]`, shifting DOWN by `-1`: `y_t = p_t` if `p_t < p_{t-1}` else `p_t - 1`), any word starting with `'a'` (`p_t=1` after Space `p_{t-1}=0`) emits `y_t = 0` (slot `0`), which old `ORD=[1..K]` rejected!
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  1. **Part 1 — Exact `OMIT_PREV_PLAINTEXT` (Shift-Down):** Space emits `{0}`, post-space letter emits `[0..K-2]`, post-letter letter emits `[1..K-2]`. Swept `CAT43` (`K=27` ALL `82` strides `[1..82]`, Finnish `K=29`, `K=30`, Alnum `K=37`), `NONCAT237` (`K=27, K=29`), and `PRNG10` (`3,297` `B`: Noita LuaJIT 2.1 + 9 modern engines, `K=27 x 32s`) = `126,088` rules.
  2. **Part 2 — `OMIT_LAST_2_OUTPUT` (Skip Both `c_{t-1}` and `c_{t-2}` -> `ORD=[1..28]`, `TRIG={0,1,2}`):** `CAT43 x all 82s` (`3,526`) + `NONCAT237 x 32s` (`7,584`) = `11,110` rules.
- **Script:** `r3_omit_prev_plaintext_shiftdown_and_omit2.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`3/3` PASS, incl. Dual Proof)
- `CALIB1 OMIT_PT 'a' M0` (`'a'` right after Space in `H5` -> `y=0`): `old(omit_out)=0`, `new(omit_pt)=1`
- `CALIB2 OMIT_PT FIN29 FO`: `status=1`
- `CALIB3 OMIT_LAST2 M0 35` (`REV`, skip last 2 emitted cards): `status=1`

## Results (`137,198` rules, `545.7s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `OMIT_PT_CAT43_ALL82S` | 3,526 | 3,526 | 100.00% | 0 | 0 | 34.7s |
| `OMIT_PT_CAT43_K29FIN` | 1,204 | 1,204 | 100.00% | 0 | 0 | 2.7s |
| `OMIT_PT_CAT43_K30FIN` | 1,118 | 1,118 | 100.00% | 0 | 0 | 2.7s |
| `OMIT_PT_CAT43_K37ALN` | 516 | 516 | 100.00% | 0 | 0 | 2.8s |
| `OMIT_PT_NC237_K27` | 7,584 | 7,584 | 100.00% | 0 | 0 | 14.0s |
| `OMIT_PT_NC237_K29` | 6,636 | 6,636 | 100.00% | 0 | 0 | 14.8s |
| `OMIT_PT_PRNG10_K27` | 105,504 | 105,504 | 100.00% | 0 | 0 | 265.8s |
| `OMIT_LAST2_CAT43_ALL82` | 3,526 | 3,481 | 98.72% | 0 | 45 | 47.3s |
| `OMIT_LAST2_NC237_32S` | 7,584 | 7,584 | 100.00% | 0 | 0 | 103.2s |
| **TOTAL** | **137,198** | **137,153** | **99.9672%** | **0** | **45** | **545.7s** |

## Scope & Interpretation
- **Observed:** `137,153/137,198` (`99.9672%`) exact `NO`, `0` `SAT`, `45` `CAP` (all `45` `CAP` are in `OMIT_LAST2_CAT43_ALL82` small strides and are `UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.0000%` (`126,088/126,088`) of `OMIT_PREV_PLAINTEXT` (shift-down `-1`) across `CAT43` (all 82 strides, Finnish `K=29/30`, Alnum `K=37`), `NONCAT237` (`K=27/29`), and `PRNG10` (`K=27`), plus `11,065/11,110` (`99.59%`) of `OMIT_LAST_2_OUTPUT`.
- **Revisit conditions:** Arbitrary unstructured `B`, `>=3`-class `OMIT_PREV_PLAINTEXT`, or higher caps on the `45` `OMIT_LAST2` CAPs.

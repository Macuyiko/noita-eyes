# N1563: Unbounded Word-Length (`max_wlen=0`) & Zero-Prior Binary `z in {0,1}^*` (`max_wlen=0, no_adj=False`) 2-Class XGAK

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Motivation:** Every prior `2-Class` sweep (`N1480`–`N1562`) assumed `max_wlen=12` (excluding `>=13`-letter English/Finnish compound words) and/or `no_adj=True` (excluding double spaces `"  "` or adjacent single-symbol triggers). `N1563` removes BOTH global formatting assumptions.
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + W1[63:93)`):
  1. **Part 1 (`max_wlen=0, no_adj=True` — Unbounded Word Length):** `CAT43` (`K=27, 29, 30, 37, OMIT_PREV K=27`), `NONCAT237` (`K=27, 29`), and `PRNG10` (`3,297` `B`: Noita LuaJIT 2.1 + 9 modern engine PRNGs, `K=27, 29, OMIT_PREV K=27`) = `289,734` rules.
  2. **Part 2 (`max_wlen=0, no_adj=False` — Completely Unconstrained Binary `z in {0,1}^*`):** `CAT43` (`K=27` with `use_e1=True` AND `use_e1=False` removing even `E1==W1` sync, `K=29`, `OMIT_PREV K=27`), `NONCAT237` (`K=27`), and `PRNG10` (`K=27`) = `117,990` rules.
- **Script:** `r3_unbounded_wlen_and_unconstrained_z_2c.py` (24-thread Numba).

## Dual Planted Arbitrary-`P_0` Calibrations (`3/3` PASS)
Each calibration confirms BOTH that the old constrained solver rejects it (`status=0`) AND our relaxed solver recovers it (`status=1`):
- `CALIB1 18-LET COMPOUND` (`K=27, s=27, M0`, 18-letter run in `H5`): `old(wlen12)=0`, `new(wlen0)=1`
- `CALIB2 DBLSP + 16-LET` (`K=27, s=35, FO`, double space `"  "` + 16-letter run in `H5`): `old(nadj/12)=0`, `new(free)=1`
- `CALIB3 FIN29 OMIT 17-LET` (`K=29 OMIT_PREV, s=31, MILK_FWD`, 17-letter run in `H5`): `old(wlen12)=0`, `new(wlen0)=1`

## Results (`407,724` rules, `489.8s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `CAT43_UNB_K27` (`wlen=0`) | 1,376 | 1,376 | 100.00% | 0 | 0 | 14.9s |
| `CAT43_UNB_K29_FIN` (`wlen=0`) | 1,204 | 1,204 | 100.00% | 0 | 0 | 0.7s |
| `CAT43_UNB_K30_FIN` (`wlen=0`) | 1,118 | 1,118 | 100.00% | 0 | 0 | 0.7s |
| `CAT43_UNB_K37_ALN` (`wlen=0`) | 516 | 516 | 100.00% | 0 | 0 | 1.0s |
| `CAT43_UNB_OMIT_K27` (`wlen=0`) | 946 | 946 | 100.00% | 0 | 0 | 0.8s |
| `NONCAT237_UNB_K27` (`wlen=0`) | 7,584 | 7,584 | 100.00% | 0 | 0 | 2.7s |
| `NONCAT237_UNB_K29` (`wlen=0`) | 6,636 | 6,636 | 100.00% | 0 | 0 | 3.2s |
| `PRNG10_UNB_K27` (`wlen=0`) | 105,504 | 105,504 | 100.00% | 0 | 0 | 40.8s |
| `PRNG10_UNB_K29_FIN` (`wlen=0`) | 92,316 | 92,316 | 100.00% | 0 | 0 | 49.5s |
| `PRNG10_UNB_OMIT_K27` (`wlen=0`) | 72,534 | 72,534 | 100.00% | 0 | 0 | 77.7s |
| `CAT43_ZFREE_K27` (`wlen=0, no_adj=False`) | 1,376 | 1,376 | 100.00% | 0 | 0 | 1.7s |
| `CAT43_ZFREE_NOE1` (`wlen=0, no_adj=False, use_e1=False`) | 1,376 | 896 | 65.12% | 0 | 480 | 125.2s |
| `CAT43_ZFREE_K29` (`wlen=0, no_adj=False`) | 1,204 | 1,204 | 100.00% | 0 | 0 | 2.0s |
| `CAT43_ZFREE_OMIT` (`wlen=0, no_adj=False`) | 946 | 946 | 100.00% | 0 | 0 | 4.6s |
| `NONCAT237_ZFREE_K27` (`wlen=0, no_adj=False`) | 7,584 | 7,584 | 100.00% | 0 | 0 | 9.2s |
| `PRNG10_ZFREE_K27` (`wlen=0, no_adj=False`) | 105,504 | 105,504 | 100.00% | 0 | 0 | 139.2s |
| **TOTAL** | **407,724** | **407,244** | **99.8823%** | **0** | **480** | **489.8s** |

## Scope & Interpretation
- **Observed:** `407,244/407,724` (`99.8823%`) exact `NO`, `0` `SAT`, `480` `CAP` (all `480` `CAP` are exclusively in `CAT43_ZFREE_NOE1` and are `UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.0000%` of all `406,348` `use_e1=True` rules across `CAT43`, `NONCAT237`, and `PRNG10` (Noita LuaJIT 2.1 + 9 modern engines) even with **zero word-length ceiling (`max_wlen=0`) AND unrestricted adjacent/double spaces (`no_adj=False`)**, plus `896/1,376` (`65.12%`) of `CAT43` with even `E1==W1` synchronization removed!
- **Revisit conditions:** Arbitrary/unknown unstructured `B in S_83`, higher caps on `CAT43_ZFREE_NOE1`, or `>=3`-class models with `max_wlen=0`.

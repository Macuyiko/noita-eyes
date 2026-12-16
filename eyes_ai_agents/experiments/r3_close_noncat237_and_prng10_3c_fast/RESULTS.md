# N1588 — High-Speed Upgraded-Solver Closure of `N1574`'s `NONCAT237` & `PRNG10` `3-Class` CAPs (`175,036/176,604 = 99.11%` NO; `100.00%` on ALL `105,504` `PRNG10` `3-Class` Rules!)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`, `cap=400k`, upgraded with `d=0` Space pre-intersection in `privW`/`privE`, `e1_h5[4..7]` narrowing, and Space-first branching (`cls = 2 - st_br[d]`). Re-runs all `N1574` `NONCAT237` (`237 B x 6 rels x 10 core s = 14,220` each) and `PRNG10` (`157` LuaJIT2.1/modern engine `B`s x `6 rels x 28s = 26,376` each) `3-Class` groups plus new `PRNG10_3C_ETAO_FAST`.
- **Calibrations (`2/2` PASS):**
  - `[CALIB1 NC237 PRE V5 FAST  ]`: `status=1`
  - `[CALIB2 PRNG10 ALPH FAST   ]`: `status=1`

## Results (`3,716.8s`)

| Group | Rules | Exact `NO` | `% NO` (vs `N1574`) | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `NC237_3C_ALPH_FAST` | 14,220 | 14,219 | 99.99% (was 87.88%) | 0 | 1 | 288.3s |
| `NC237_3C_EVEN_FAST` | 14,220 | 14,220 | 100.00% (was 87.04%) | 0 | 0 | 187.9s |
| `NC237_3C_ETAO_FAST` | 14,220 | 14,220 | 100.00% (was 89.51%) | 0 | 0 | 257.4s |
| `NC237_3C_FIN8V_FAST` | 14,220 | 12,653 | 88.98% (was 73.31%) | 0 | 1,567 | 444.7s |
| `NC237_3C_PRE_V5_FAST` | 14,220 | 14,220 | 100.00% (was 95.96%) | 0 | 0 | 239.8s |
| `PRNG10_3C_PRE_V5_FAST` | 26,376 | 26,376 | 100.00% (was 60.17%) | 0 | 0 | 506.0s |
| `PRNG10_3C_ALPH_FAST` | 26,376 | 26,376 | 100.00% (was 25.99%) | 0 | 0 | 548.5s |
| `PRNG10_3C_EVEN_FAST` | 26,376 | 26,376 | 100.00% (was 18.04%) | 0 | 0 | 650.4s |
| `PRNG10_3C_ETAO_FAST` | 26,376 | 26,376 | 100.00% (NEW!) | 0 | 0 | 513.0s |
| **TOTAL** | **176,604** | **175,036** | **99.1121%** | **0** | **1,568** | **3,716.8s** |

## Takeaways & Scope Boundaries
- Closes **`59,506 / 61,074` (`97.43%`)** of all `N1574` `3-Class` CAPs (`0` SAT) — including **`105,504 / 105,504` (`100.0000%`, `0` CAP)** across all 4 `PRNG10` `3-Class` groups (`PRE_V5`, `ALPH`, `EVEN`, and new `ETAO`) and **`56,879 / 56,880` (`99.998%`)** across `K=27` `NONCAT237` `3-Class` (`ALPH`, `EVEN`, `ETAO`, `PRE_V5`).
- `1,568` CAP rules (`1,567` in `NC237_3C_FIN8V`, `1` in `NC237_3C_ALPH`) remain `UNKNOWN`; unbracketed `d=0,3,8`, untested `PRNG10` seeds beyond the `157`-`B` subset, and arbitrary unstructured `B` remain outside scope.

# N1577 — Complete Uncoupled `(s0, s1)` Torus Closure in `3-Class XGAK` (`58,312/58,312 = 100.0000%` NO on `K=27`, incl. Entire `82 x 81` `Z_83 x Z_83` Torus on `VOWELS_5`; `63,862/64,360 = 99.23%` Total)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`, `cap=400k`. Permanently eliminates the `"coupled (s0, s1) relation"` caveat of all prior `3-Class` sweeps.
  - **Part 1 — All `992` Uncoupled Zero-Repeat `(s0, s1) in [26..57]^2 (s0 != s1)` across `TOP8 B` (`7,936` rules each):** `VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6` (`K=27`), plus all `756` `(s0, s1) in [28..55]^2 (s0 != s1)` for `FIN8V` (`K=29`, `6,048` rules).
  - **Part 2 — Entire `Z_83 x Z_83` Torus (ALL `82 x 81 = 6,642` Uncoupled `(s0, s1) in [1..82]^2, s0 != s1`, zero stride assumptions!)** on `VOWELS_5` x `TOP4 B` (`MONGEAN_0, FARO_OUT, FARO_IN, REV`: `26,568` rules).
- **Calibrations (`2/2` PASS on genuinely uncoupled pairs):**
  - `[CALIB1 UNCOUP (31,47) V5 FO]`: `status=1`
  - `[CALIB2 UNCOUP (11,53) V5 M0]`: `status=1`

## Results (`1,661.9s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `UNCOUP_ZR_V5_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 167.4s |
| `UNCOUP_ZR_ALPH_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 169.3s |
| `UNCOUP_ZR_EVEN_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 182.5s |
| `UNCOUP_ZR_ETAO_T8` | 7,936 | 7,936 | 100.00% | 0 | 0 | 230.1s |
| `UNCOUP_ZR_FIN8V_T8` | 6,048 | 5,550 | 91.77% | 0 | 498 | 266.6s |
| `UNCOUP_TORUS82_V5_T4` | 26,568 | 26,568 | 100.00% | 0 | 0 | 597.9s |
| **TOTAL** | **64,360** | **63,862** | **99.2262%** | **0** | **498** | **1,661.9s** |

## Takeaways & Scope Boundaries
- **`100.0000%` exact `NO` (`58,312/58,312`, `0` SAT, `0` CAP)** across every single `K=27` uncoupled `(s0, s1)` test — including all `992` zero-repeat pairs across `TOP8 B` on 4 partitions AND **every single one of all `6,642` non-diagonal `(s0, s1) in [1..82]^2` pairs** across `TOP4 B` on `VOWELS_5`!
- `498` `FIN8V` CAP rules remain `UNKNOWN`; unbracketed `d=0,3,8`, non-`TOP8`/`TOP4` `B`, non-commuting `(U0, U1)`, and arbitrary partitions remain outside scope.

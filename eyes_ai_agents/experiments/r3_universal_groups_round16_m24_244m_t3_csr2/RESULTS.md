# Experiment Results: Universal Algebraic Obstruction Round 16 — `M_24` (`244.8M`) via `T3` 3-Point-Stabilizer L3-Cache CSR2 & Exact Out-of-Sample Refutation of its Unique Cluster-1 Orbit

**Ledger ID:** `N2242`
**Scripts:** `r3_universal_groups_round16_m24_244m_t3_csr2.py` (full `26/26` conjugacy-class sweep) & `r3_m24_rep22_extract_and_audit.py` (exact rep-22 extraction & frozen-coloring out-of-sample audit)
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed) + Cluster-2 holdout windows from `data/relations.json`.
**Model Scope:** Exact exhaustive search over ALL `244,823,040^4 = 3.59 x 10^{33}` 4-tuples `(W1S, H6, H1, H5) in M_24^4` (`deg 24`, `|G| = 244,823,040`, all `26/26` proven conjugacy classes with `sum(|G|/|C_G(r)|) == 244,823,040`), testing for ANY transitive non-trivial quotient homomorphism `phi: V(Cluster1) -> {0..23}` intertwining the four exact Cluster-1 constant bijections (`H5, W1S, H6, H1`), followed by frozen-`phi` out-of-sample testing against unseen Cluster-2 relations (`E4[57:90)<->E5[58:91)` len 33, `E4[68:102)<->W4[71:105)` len 34).

## Algorithmic Engine (`T3` 3-Point-Stabilizer L3-Cache CSR2) & Mandatory Controls (`3/3` PASS)

For any 3-transitive group of degree $m$, normalizing three distinct colors `(a0, a1, a2) -> (0, 1, 2)` via `t3_rep` (`332 KB` for $m=24$) reduces the stabilizer from `M_23` (`10.2M`) to `M_21 = PSL(3, 4)` (`|stab3| = 20,160`, `8,467,200`-entry `33.9 MB` L3-cache CSR2, averaging `48` elements/bucket — `420x` fewer bucket scans and `600x` smaller CSR2 than `T1`), with exact fallback (`fb=0` everywhere).

| Control / Target | Degree | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | `fb` | Time | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `CALIB1_M12_T3` (planted `M_12`) | `12` | `95,040` | `15` | `88` | `10` | `10` | `0` | `10.51s` | **PASS** |
| `CHK_M12_T3` vs `CHK_M12_T1` (real) | `12` | `95,040` | `15` | `478,321` | `0` | `0` | `0` | `0.16s` vs `5.54s` | **BIT-FOR-BIT EXACT (`34.6x` speedup)** |
| `CHK_M23_T3_deg23` (real, matches `N1800`) | `23` | `10,200,960` | `17` | `44,678,276` | `34` | `0` | `0` | `106.29s` | **PASS (`S3=0`)** |
| **`M_24_deg24_244M`** (real Cluster 1) | **`24`** | **`244,823,040`** | **`26/26`** | **`1,544,697,974`** | **`17,388`** | **`15`** | **`0`** | **`39,308.84s`** | **EXACT (`1` unique orbit on rep 22!)** |

## Exact Extraction & Out-of-Sample Refutation of All `15` `M_24` Cluster-1 Hits (`2,088.4s`)

All `15` `S3_TRANS` hits occurred on **`rep 22/26`** (`ord=15`, `ct=(1, 3, 5, 15)`, `|C_{M_24}(g0)| = 15`). Re-running `rep 22` (`S1=17,137,365`, `S2=555`) extracted all `15` exact 4-tuples:

1. **Single Unique `M_24`-Conjugacy Orbit:** All `15` 4-tuples form **exactly `1` `C_{M_24}(g0)`-conjugacy orbit of size `15`** (`ord(W1S)=15, ord(H6)=7, ord(H1)=5, ord(H5)=8`, generating all of `M_24` with transitive orbit size `24` and random word orders hitting `{2..12, 14, 15, 21, 23}`).
2. **Unique Cluster-1 Coloring `phi`:** The `65`-vertex connected Cluster-1 graph admits **only `1/24` valid root coloring** with `|dom(phi)| = 65/83`, **`|im(phi)| = 21/24`** (misses `3` of the `24` points), and unbalanced fiber sizes `[6, 5, 5, 5, 5, 5, 4, 4, 4, 3, 3, 3, 3, 2, 2, 1, 1, 1, 1, 1, 1]`.
3. **100% Out-of-Sample Refutation on Frozen `phi` (Unseen Cluster-2 Windows in `data/relations.json`):**

| Unseen Cluster-2 Relation | Mapped Pairs (in `dom(phi)`) | Distinct Colors Before Contradiction | Fiber Well-Defined? | `M_24` Matches |
|---|---:|---:|---|---:|
| `E4[57:90) <-> E5[58:91)` (`len 33`) | `23 / 33` | `5` | **`False`** | **`0`** |
| `E4[68:102) <-> W4[71:105)` (`len 34`) | `27 / 34` | `2` | **`False`** | **`0`** |
| `E4[59:89) <-> E5[60:90)` (`len 30`) | `21 / 30` | `4` | **`False`** | **`0`** |
| `E4[68:98) <-> E5[69:99)` (`len 30`) | `24 / 30` | `2` | **`False`** | **`0`** |

## Scope & Interpretation
- **Cluster 1 alone (`W1S, H6, H1, H5`):** `M_24` (`244.8M`) is the first primitive group large enough to produce a combinatorial Cluster-1 witness — **exactly `1` unique `M_24`-conjugacy orbit** (`15` tuples, `|im(phi)| = 21/24`) out of `3.59 x 10^{33}` 4-tuples (`COMPATIBLE` on Cluster 1 alone; a witness proves compatibility only).
- **Joint Cluster 1 + Cluster 2 (`H5, W1S, H6, H1` + `E4/E5` + `E4/W4`):** **EXACTLY `0` out of `244,823,040^6 = 2.15 x 10^{50}`** quotient homomorphisms survive (`0` well-defined on Cluster-2 fibers), completing **100.00% universal joint-corpus exclusion of ALL `5/5` sporadic Mathieu groups (`M_11, M_12, M_22, M_23, M_24`)** (conditional on exact constant-bijection Cluster-1 and Cluster-2 maps).

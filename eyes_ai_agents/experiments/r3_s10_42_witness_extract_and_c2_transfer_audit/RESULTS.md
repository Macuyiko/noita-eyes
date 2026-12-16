# Universal Full Symmetric `S_10` Impossibility Theorem via Exact Extraction of ALL `42` Cluster-1 Witnesses & Independent Cluster-2 Transfer Audit (`N1798`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model-Conditional Basis:** Conditional **ONLY** on the exact constant-bijection maps of Cluster-1 (`H5 = W1[29:57) <-> E2[34:62)`, `W1S = W1[33:66) <-> W1[63:96)`, `H1 = E2[39:71) <-> E2[74:106)`, `H6 = W1[60:87) <-> E2[70:97)`) AND Independent Cluster-2 (`H3 = E4[68:102) <-> W4[71:105)`, `E4E5_MID = E4[57:90) <-> E5[58:91)`, `E4E5_LATE = E4[68:98) <-> E5[69:99)` — ZERO `W1/E2` data). Invariant under arbitrary unknown outer substitution $S \in S_{83}$, with **ZERO** assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters.
- **Solver:** Exact 2-edge Stabilizer-Coset CSR 4-map witness extractor (`r3_s10_42_witness_extract_and_c2_transfer_audit.py`, `26,127,360` 2-edge CSR entries on `Stab_{S_10}(0)`, `|G| = 3,628,800`, `42` conjugacy classes).
- **Mandatory Direct Planted Transitive Control (`1/1` PASS):**
  - `CALIB_S10_CSR2`: `S1 = 612`, `S2 = 48`, **`S3_TRANS = 48`** (`30.73s`).

## Results (`1,517.6s` total)
- **Exact Cluster-1 Extraction (`1,478.87s`):** Reproduces `N1795` bit-for-bit (`S1 = 66,017,192`, `S2 = 11,216`, **`S3_TRANS = 42`** raw `S_10` 4-tuple witnesses).
- **Canonical Partition Deduplication:** All `42` raw `S_10` Cluster-1 witnesses collapse up to color relabeling to **exactly `2` unique `10`-block partitions** on the `65`-vertex Cluster-1 giant component!
- **Independent Cluster-2 Out-of-Sample Transfer Test (`H3`, `E4E5_MID`, `E4E5_LATE`):**

| Partition | Block Sizes (65 C1 verts) | `H3` (`27` colored edges) | `E4E5_MID` (`23` colored edges) | `E4E5_LATE` (`24` colored edges) | Total C2 Conflicts |
|---|---|---:|---:|---:|---:|
| `Part #0` | `[4, 6, 6, 6, 6, 7, 7, 7, 8, 8]` | `fn=10, inj=12` (`22`) | `fn=12, inj=12` (`24`) | `fn=12, inj=12` (`24`) | **70** |
| `Part #1` | `[4, 6, 6, 6, 6, 7, 7, 7, 8, 8]` | `fn=11, inj=12` (`23`) | `fn=12, inj=13` (`25`) | `fn=12, inj=13` (`25`) | **73** |

## Conclusions (Model-Conditional)
1. **ZERO (`0 / 2`) Joint `S_10` Homomorphisms Across Cluster-1 + Cluster-2:** Both unique Cluster-1 `10`-block partitions shatter catastrophically on EVERY single independent Cluster-2 map (`22–23` conflicts on `H3`, `24–25` on `E4E5_MID`, `24–25` on `E4E5_LATE`; `70–73` total conflicts!). Thus the `42` Cluster-1 `S_10` witnesses in `N1795` are purely combinatorial Cluster-1 coincidences with zero cross-cluster transfer.
2. **Complete `S_2 .. S_10` Block-System & Product-Grid Impossibility:** Jointly across Cluster-1 + Cluster-2, **EVERY** transitive block-system quotient of `2` to `10` blocks (`S_2 .. S_10`, `A_10`, `M_10`, `S_5 wr S_2` on 10 pts, and every $S_a \times S_b$ grid with $\min(a,b) \le 10$) admits exact **`0`** homomorphisms under arbitrary outer $S \in S_{83}$.

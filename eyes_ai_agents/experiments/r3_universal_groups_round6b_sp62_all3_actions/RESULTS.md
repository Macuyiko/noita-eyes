# Universal Algebraic Obstruction Theorem Round 6B — Complete Symplectic `Sp(6, 2)` (`~= W(E_7)/{+-1}`) in ALL THREE Primitive Actions (`28`, `36`, `63` pts) (`N1792`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model-Conditional Basis:** Conditional **ONLY** on the four exact constant-bijection Cluster-1 maps (`H5 = W1[29:57) <-> E2[34:62)`, `W1S = W1[33:66) <-> W1[63:96)`, `H1 = E2[39:71) <-> E2[74:106)`, `H6 = W1[60:87) <-> E2[70:97)`). Invariant under arbitrary unknown outer substitution $S \in S_{83}$, with **ZERO** assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters.
- **Solver:** Fast `uint8` exact conjugacy-BFS (using all `8` symplectic transvection generators -> exact `30` conjugacy classes of `Sp(6, 2)`) + `O(1)` Stabilizer-Coset CSR 4-map solver (`r3_universal_groups_round6b_sp62_pgammal281.py`).
- **Mandatory Direct Planted Transitive Control (`1/1` PASS):**
  - `CALIB1_SP6_2_28` (`deg 28`, `|G|=1,451,520`, `30` conj classes): `S1 = 144`, `S2 = 144`, **`S3_TRANS = 144`** (`29.09s`).
- **Note:** `PGammaL(2, 81)` was cancelled before its pure-Python table finished and moved to Round 7 with a fast Numba `uint8` table builder.

## Results (ALL `3/3` Primitive Actions of `Sp(6, 2)` = Exact `S2 = 0, S3_TRANS = 0`!)

| Primitive Action of `Sp(6, 2)` | Degree | `|G|` | Conj Classes | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Sp(6, 2)` on minus-type quadratic forms $O^-(6, 2)$ (28 bitangents) | 28 | 1,451,520 | 30 | 13,019,957 | **0** | **0** | 39.37s |
| `Sp(6, 2)` on plus-type quadratic forms $O^+(6, 2)$ (36 Aronhold sets) | 36 | 1,451,520 | 30 | 12,444,950 | **0** | **0** | 28.30s |
| `Sp(6, 2)` on nonzero vectors of $\mathbb{F}_2^6$ | 63 | 1,451,520 | 30 | 12,904,628 | **0** | **0** | 41.08s |

## Conclusions (Model-Conditional)
All three classical primitive actions of the symplectic group $\text{Sp}(6, 2) \cong W(E_7)/\{\pm 1\}$ (`|G| = 1,451,520`, degrees `28`, `36`, `63`) admit exact **`0`** transitive homomorphisms (`S2 = 0, S3_TRANS = 0`) on Cluster-1, universally excluding every linear/symplectic/quadratic-form mechanism over $\mathbb{F}_2^6$ under arbitrary outer $S \in S_{83}$.

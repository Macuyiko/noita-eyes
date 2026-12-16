# Universal Imprimitive Block-System & Homological Obstruction Theorem (All Abelian, All Dihedral $D_m$ for All $m \ge 2$, & All Arbitrary $S_2, S_3, S_4, S_5$ Block Partitions) (`N1760`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Cluster-1 Schreier Graph (`H5, W1S, H1, H6`):** `65/83` active cards in `1` single connected component, `96` unique directed edges, `32` independent fundamental cycles.

## Theorem (Model-Conditional on Exact Constant-Bijection Cluster-1 Maps)
For any right-action deck cipher on $83$ cards (transitive OR intransitive on an active orbit $\Omega$ of size $\ge 65$) whose transition group $G \le S_{83}$ preserves a non-trivial block system of $m \ge 2$ blocks ($\Omega = B_0 \sqcup \dots \sqcup B_{m-1}$), the induced action defines a transitive homomorphism $\phi : G \to S_m$ such that $\phi(M_i)$ maps the block of $u$ to the block of $v$ for every edge $(u \to v)$ of $M_i \in \{H5, W1S, H1, H6\}$.

1. **Exact First-Homology / Abelian Obstruction (ALL $m \ge 2$, ALL Abelian Groups $A$):**
   - The exact integer Smith Normal Form (SNF) of the `32 x 4` fundamental-cycle relation matrix of `H5 + W1S + H1 + H6` is **`[1, 1, 1, 1]`** (unit determinant — trivial abelian block quotient!).
   - **All 4/4 Leave-One-Window-Out Triples** also have exact SNF **`[1, 1, 1]`**:
     - Drop `H5` (`V=65, cyc=11`): `[1, 1, 1]`
     - Drop `W1S` (`V=61, cyc=8`): `[1, 1, 1]`
     - Drop `H1` (`V=63, cyc=8`): `[1, 1, 1]`
     - Drop `H6` (`V=61, cyc=13`): `[1, 1, 1]`
   - **Consequence:** **ZERO** non-trivial cyclic ($\mathbb{Z}_m$) or arbitrary Abelian ($A$, e.g. 2D torus $\mathbb{Z}_a \times \mathbb{Z}_b$) block systems of **ANY** order $m \ge 2$ exist.
2. **Exact Infinite-Order Dihedral Block Obstruction (ALL $D_m$ for ALL $m \ge 2$ to $\infty$):**
   - For each of the `16` flip vectors $(f_0, f_1, f_2, f_3) \in \{0, 1\}^4$, fixing $\text{col}(r_0) = 0$ (WLOG by translation in $D_m$) expresses every vertex color on the BFS spanning tree as an exact $\mathbb{Z}$-linear form in $(k_0, k_1, k_2, k_3)$, turning all `32` chords into a `32 x 4` homogeneous integer system over $\mathbb{Z}_m$.
   - **Planted Control (`D_7`, `77 = 7 x 11` cards):** Recovers exact flip vector `((0, 1, 0, 1), [1, 1, 1, 7])` (`PASS`).
   - **Real Cluster-1:** **`0/16`** flip vectors have SNF $\neq [1, 1, 1, 1]$ — EVERY flip vector has exact SNF **`[1, 1, 1, 1]`**!
   - **All 4/4 Leave-One-Window-Out Triples:** **`0/8`** non-unit flip vectors on EVERY triple (`Drop H5`, `Drop W1S`, `Drop H1`, `Drop H6` all give `0/8` -> `32/32` unit SNFs!).
   - **Consequence:** **ZERO** non-trivial Dihedral block systems $G \to D_m$ exist for **ANY** integer $m \ge 2$!
3. **Exact Exhaustive Arbitrary Non-Abelian / Non-Solvable Block Systems ($G \to S_m$ for $m = 2, 3, 4, 5$):**
   - `m = 2` (`S_2`, `16` homomorphisms — e.g. `82 = 2x41`, `80 = 2x40`, `78 = 2x39`): **`0` transitive block colorings!**
   - `m = 3` (`S_3`, `1,296` homomorphisms — e.g. `81 = 3x27`, `78 = 3x26`, `75 = 3x25`): **`0` transitive block colorings!**
   - `m = 4` (`S_4`, `331,776` homomorphisms — e.g. `80 = 4x20`, `76 = 4x19`, `72 = 4x18`): **`0` transitive block colorings!**
   - `m = 5` (`S_5`, `207,360,000` homomorphisms incl. non-solvable `A_5` — e.g. `80 = 5x16`, `75 = 5x15`, `70 = 5x14`; planted `S_5` control on `80 = 5x16` cards recovered `6` transitive hits -> `PASS`!): **`0` transitive block colorings!** (`10.59s`).

## Universal Consequence & Scope
- Regardless of alphabet size $K \in [2..83]$, class count (`2..83`), readout (Plain, `PRE-STEP`, `OMIT_PREV`, Multi-Bank, homophonic), prose formatting, internal within-block shuffles, initial deck $P_0 \in S_{83}$, headers, or stutters: **NO** right-action deck cipher compatible with exact constant-bijection Cluster-1 can preserve ANY Abelian block system (any $m \ge 2$), ANY Dihedral block system ($D_m$, any $m \ge 2$), or ANY arbitrary $2$-, $3$-, $4$-, or $5$-block partition of its active deck.
- Explicitly model-conditional on exact constant-bijection `H5, W1S, H1, H6` (with Abelian & Dihedral results holding even under any 3 of the 4 windows). Non-abelian/non-dihedral block actions on $m \ge 6$ blocks (e.g. $G \to S_6, \dots, S_9$), primitive/full $A_{83}/S_{83}$ actions, and non-deck ciphers remain outside this theorem's scope.

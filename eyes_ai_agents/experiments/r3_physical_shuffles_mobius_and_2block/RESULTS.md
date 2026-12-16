# N1512: Physical Card Shuffles (Klondike, Down-Under, 2D-Grid, Rail-Fence, Imperfect Riffles), $F_{83}$ Power/Möbius Maps, and Non-Contiguous 2-Block Split Alphabets (77,740 Arbitrary-$P_0$ Rules)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6` + `W1[63:93)` replay for Plain; `solve_single_rule` for `OMIT_PREV`; arbitrary unknown $P_0 \in S_{83}$, `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`).
- **Part 1 (1,710 unique non-cyclic new $B$ permutations; 156 core for `OMIT_PREV`):**
  - Klondike shuffles (`k=1..5` top+bottom peel, fwd/rev, `1x/2x/3x` + inverses)
  - Australian / Down-Under deals (`k=1..12`, under-first & deal-first, `1x/2x` + inverses)
  - 2D-Grid / Matrix transposes (`r=2..41` $\times$ 5 read orders + inverses) & Rail-Fence (`r=2..20` + inverses)
  - Outside-In, Inside-Out, Odd-Even-Rev, and Center-Peel deals (+ inverses)
  - Imperfect Riffle-Chunk shuffles (cut `c=20..62` step 2, chunk pairs `(k1,k2)` + inverses)
  - Finite-field $\mathbb{F}_{83}$ nonlinear bijections: power maps $x \mapsto (x+c)^e \bmod 83$ (all 40 $\gcd(e,82)=1, e>1$ $\times$ 8 shifts $c$), Möbius inversions $x \mapsto k(x+d)^{-1} \bmod 83$ (`-d -> 0`, 8 multipliers $k \times 83$ shifts $d$), cycle-walking 7-bit reversal, Gray code (+ inv), and base-$b$ digit reversals (`b=3..9`).
- **Part 2 (Non-Contiguous 2-Block Split Alphabets $\text{ORD} = [1..k] \cup [\text{off}..\text{off}+25-k], \text{SP}=\{0\}$):**
  - 4 canonical splits `(13,42)`, `(5,42)`, `(13,33)`, `(5,27)` $\times$ all 43 catalog $B$ $\times$ all 82 strides = `14,104` rules
  - 24 wider splits (`k in {5,8,10,13,16,21}`, `gap in {6,14,26,38}`) $\times$ TOP8 catalog $B$ $\times$ all 82 strides = `15,744` rules
- **Script:** `r3_physical_shuffles_mobius_and_2block.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
All 3 planted arbitrary-$P_0$ calibrations passed before the sweep:
- `KLOND_PLAIN` (`Klondike k=1`, Plain `s=35`): `status=1`
- `MOB_OMIT` ($x \mapsto x^{-1} \bmod 83$, `OMIT_PREV s=14`): `status=1`
- `2BLOCK_13+13` (`ORD=[1..13] U [42..54]`, `MONGEAN_0`, Plain `s=18`): `status=1`

## Results (357.3s wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `PHYS_GRID_F83_PLAIN` | 1,710 unique new $B \times 26$ Plain strides (`[29..54]`) | 44,460 | 44,460 (100.0000%) | 0 | 0 | 163.8s |
| `PHYS_GRID_F83_OMIT` | 156 core new $B \times 22$ viable `OMIT_PREV` strides | 3,432 | 3,432 (100.0000%) | 0 | 0 | 40.7s |
| `2BLOCK_CANON_43B_82S` | 4 canonical 2-block splits $\times 43 B \times 82$ strides | 14,104 | 14,103 (99.9929%) | 0 | 1 | 93.6s |
| `2BLOCK_WIDE_8B_82S` | 24 wider 2-block splits $\times$ TOP8 $B \times 82$ strides | 15,744 | 15,744 (100.0000%) | 0 | 0 | 59.2s |
| **TOTAL** | **All 4 slices** | **77,740** | **77,739 (99.9987%)** | **0** | **1** | **357.3s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** 77,739/77,740 rules (and via `N1338` stride theorem, all 82 Plain `K=27` strides across all 1,710 new $B$ = 140,220 pairs).
- **Outside scope / UNKNOWN:** 1 capped rule in `2BLOCK_CANON_43B_82S` remains UNKNOWN; `OMIT_PREV` on the remaining 1,554 non-core $B$ and 2-block splits, `no_adj=False`, `K>27`, arbitrary 3+ block subsets, and non-catalog $B \in S_{83}$.

# N1517: Arbitrary Single Swaps `swap(a,b)`, Sub-Deck Shuffles, Disjoint Block Swaps, Cut-Shuffle-Cut (`R^{-c} B_0 R^c` & `R^{c1} B_0 R^{c2}`), and Extended PRNG Seeds as $B$ (`380,562` Arbitrary-$P_0$ Rules — `100.0000%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** 2-Class XGAK `{letter -> R^s, space -> B}` with arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6`, Plain `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`).
- **`14,637` unique non-cyclic structured $B$ permutations (all 0%-tested):**
  1. All `3,403` arbitrary single swaps $\operatorname{swap}(a, b)$ ($0 \le a < b < 83$, including non-0-anchored swaps).
  2. Sub-deck shuffles acting only on `[lo..hi)` (`(0,27), (1,27), (0,26), (0,32), (0,41), (0,42), (27,83), (41,83), (42,83), (1,83)`) via sub-range reverse, all $L-1$ sub-rotations, Faro-out/in, and Mongean while fixing the complement.
  3. Disjoint block swaps `[a..a+w) <-> [b..b+w)` for $w \in \{2,3,4,5,8,10,13,16,20,26,27,32,41\}$.
  4. Cut-Shuffle-Cut: all $43 \times 82$ cyclic conjugates $R^{-c} \circ B_0 \circ R^c$ of the 43-shuffle catalog, plus double-cuts $R^{c_1} \circ B_0 \circ R^{c_2}$ for `TOP4` (`MONGEAN_0, FARO_OUT, REV, PILES_3_FWD`) $\times 15 \times 15$ cuts.
  5. Extended Petri `PM_FLR` & `MSVC(sd^12)` seeds as $B$: `0`, `2501..3500`, famous constants (`1337, 31337, 42069, 314159, 0xDEADBEEF`, etc.), and Noita Early Access (`1569283200..60`), 1.0 (`1602720000..60`), and Epilogue (`1617062400..60`) launch timestamps.
- **Strides:** All `26` mathematically possible Plain `K=27` strides $s \in [29..54]$ (`380,562` rules), which implies all `82` strides (`1,200,234` pairs) via `N1338`.
- **Script:** `r3_subdeck_cut2_swapab_b.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
All 3 planted arbitrary-$P_0$ calibrations passed before the sweep:
- `SWAP_26_27` (`s=35`): `status=1`
- `SUB_REV_0_27` (`s=37`): `status=1`
- `CONJ_13_FO` (`s=42`): `status=1`

## Results (`214.0s` wall time)
- **`SUBDECK_CUT2_SWAPAB TOTAL` (`14,637 B × 26 s = 380,562` rules):** **`380,562 / 380,562 (100.0000%)` exact NO, `0 SAT`, `0 CAP`** (`214.0s`).

## Exact Exclusion Scope & Limitations
- **Excluded (0 CAP, arbitrary $P_0 \in S_{83}$):** All `14,637` structured $B \times$ all `82` Plain `K=27` strides (`1,200,234` pairs via `N1338`) under `no_adj=True, max_wlen=12`.
- **Outside scope:** `OMIT_PREV`, `no_adj=False`, `K>27`, `>2` classes, and unstructured $B \in S_{83}$ outside these families.

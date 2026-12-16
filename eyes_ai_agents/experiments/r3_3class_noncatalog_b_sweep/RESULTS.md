# N1525: Non-Catalog Programmer & Noita-Keyword $B$ in Commuting 3-Class Vowel/Consonant XGAK (`237 B × 6 rels × 26 s = 36,972` Arbitrary-$P_0$ Rules — `100.00%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** Commuting 3-Class XGAK `{Consonants -> R^{s_c}, Vowels -> R^{s_v}, Space -> B}` (`VOWELS_5`, arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + W1[63:93)`, bracketed `E1/W1` spaces `d=0,3,8`, `vr<=3, cr<=5, max_wlen=12, cap=300,000`) tested on **`237` unique non-catalog $B$ permutations** (0%-tested in all prior 3-Class sweeps, which only used the 43 basic catalog $B$):
  1. Physical / Grid / $\mathbb{F}_{83}$: Klondike (`k=1..3`, inv, `2x`), Down-Under (`k=1..4`, inv), 2D-Grid transposes (`r=3..13` col & snake), Rail-Fence (`r=2..7`), Out-In / In-Out, $\mathbb{F}_{83}$ power maps ($x^3, x^5, x^7, x^9, x^{81}$) & Möbius $x^{-1} \bmod 83$, BitRev7, Gray7.
  2. Cut-Shuffles & 2-Stage Compositions: $R^c \circ B_0$ & $B_0 \circ R^c$ (`TOP4 × 8 cuts`) and $B_1 \circ B_2$ (`TOP4 × TOP4`).
  3. STL / Simple Swaps / Sub-Deck / Triple-Cut: `swap(0,j)`, `pop(0)->j`, `std::reverse(0,k)`, `triple_cut`.
  4. Top `40` Noita/Finnish/Hermetic/Purho keywords (`"noita"`, `"nolla"`, `"petri"`, `"purho"`, `"eyes"`, `"sampo"`, `"kalevala"`, `"cauldron"`, `"emerald"`, `"alchemy"`, `"kolmisilma"`, `"hiisi"`, `"mina"`, etc.) $\times$ `{Python random.Random(kw), Petri PM_FLR(fnv1a), RC4-KSA_1(kw)}`.
- **Scope:** `237 B × 6` natural `(s_c, s_v)` relations (`V=0, C=0, V=2s, V=-s, V=s+1, V=s-1`) $\times 26$ base strides $s \in [29..54]$ = `36,972` arbitrary-$P_0$ rules.
- **Script:** `r3_3class_noncatalog_b_sweep.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
Both planted arbitrary-$P_0$ calibrations passed before the sweep:
- `3C KLOND_1` (`s=35/70`): `status=1` (`2,890` nodes)
- `3C RC4_NOITA` (`s=35/70`): `status=1` (`10,807` nodes)

## Results (`420.9s` wall time)
- **`3C_NONCAT_B TOTAL` (`237 B × 6 rels × 26 s = 36,972` rules):** **`36,972 / 36,972 (100.00%)` exact NO, `0 SAT`, `0 CAP`** (`420.9s`).

## Exact Exclusion Scope & Limitations
- **Excluded (0 CAP, arbitrary $P_0 \in S_{83}$):** All `36,972` tested `(B, s_c, s_v)` triples under `VOWELS_5`, `vr<=3, cr<=5, max_wlen=12`.
- **Outside scope:** Base strides $s \notin [29..54]$, uncoupled `(s_c, s_v)` outside the 6 natural relations, `OMIT_PREV`, non-vowel partitions, and unstructured $B \in S_{83}$ outside these 237 permutations.

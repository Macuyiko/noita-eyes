# N1516: Non-PRNG Keyword-Derived $B$ & $P_0$ (`RC4-KSA`, `SwapChain`, `KeyedCol`, `SHA256/MD5/FNV-Sort`) and Within-Word Period-2 Alternating Strides `(s_even, s_odd)` (`255,034` Arbitrary-$P_0$ Rules — `100.0000%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Part 1 (`9,609` unique non-PRNG keyword permutations from `1,356` case-expanded Noita/Finnish/Kalevala/Hermetic/Alchemy/Purho keywords):**
  - Constructions (all 0%-tested in `N1501` which used PRNG Fisher-Yates): `RC4-KSA mod 83` (1-pass & 3-pass), `Swap-Chain` (`swap(S[i], S[(i+key[i%L])%83])`), `Keyed Columnar Transposition`, `SHA256-Sort` (`f"{kw}{i}"` & `f"{kw}:{i}"`), `MD5-Sort`, and `FNV1a-Sort`.
  - **Part 1A (`P_0`):** Mechanism-agnostic pos-0 header-arc (`harc <= 9`) screen across all `9,609` unique permutations (valid for any cipher, $B$, or opening).
  - **Part 1B (`B`):** Cluster-1 exact 4-map solver (arbitrary $P_0 \in S_{83}$, Plain `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`) across all `9,609` non-cyclic $B \times 26$ Plain strides $s \in [29..54]$ = `249,834` rules (implies all 82 strides = `787,938` pairs via `N1338`).
- **Part 2 (`WPOS_ALT_P2`, Within-Word Period-2 Alternating Letter Strides `(s_even, s_odd)`):**
  - At each letter, `wpos % 2 == 0` applies $R^{s_{\text{even}}}$, `wpos % 2 == 1` applies $R^{s_{\text{odd}}}$; space applies $B$ and resets `wpos = 0` (preserving all 34 bijective isomorphs and all even-length literal re-syncs!).
  - Scope: `TOP8` catalog $B \times$ all $26 \times 25 = 650$ ordered $(s_{\text{even}} \neq s_{\text{odd}}) \in [29..54]^2$ = `5,200` arbitrary-$P_0$ rules (testing both initial parities `w0 % 2 in {0, 1}` at pos 25, Plain `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`).
- **Script:** `r3_keyed_nonprng_b_and_wpos_alt.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
Both planted arbitrary-$P_0$ calibrations passed before the sweep:
- `RC4_KSA_NOITA` ($B = \text{RC4-KSA}_1(\text{"noita"})$, Plain `s=35`): `status=1`
- `WPOS_ALT` (`s_even=31, s_odd=43, MONGEAN_0`, odd initial parity `w0%2=1`): `status=1`

## Results (`155.8s` wall time)
| Slice | Scope | Rules / Decks | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `PART 1A P0 HARC<=9` | 9,609 unique non-PRNG keyword $P_0$ | 9,609 decks | 0 `harc<=9` hits | 0 | 0 | 0.4s |
| `PART 1B NONPRNG_KW_B` | 9,609 unique non-PRNG keyword $B \times 26$ Plain strides | 249,834 | **249,834 (100.0000%)** | 0 | **0** | 120.6s |
| `PART 2 WPOS_ALT_P2` | `TOP8` $B \times 650$ `(s_even != s_odd)` pairs (both parities) | 5,200 | **5,200 (100.0000%)** | 0 | **0** | 34.8s |
| **TOTAL (Cluster-1)** | **Parts 1B + 2** | **255,034** | **255,034 (100.0000%)** | **0** | **0** | **155.4s** |

## Exact Exclusion Scope & Limitations
- **Excluded (0 CAP, arbitrary $P_0 \in S_{83}$):** All `249,834` non-PRNG keyword $B$ rules (implying all 82 Plain `K=27` strides = `787,938` pairs via `N1338`), all `9,609` non-PRNG keyword $P_0$ under contiguous pos-0 headers (`harc<=9`), and all `5,200` `TOP8` period-2 within-word alternating stride pairs in `[29..54]^2`.
- **Outside scope:** Keywords outside the curated `1,356`-string list, `OMIT_PREV`, `no_adj=False`, `K>27`, period $\ge 3$ within-word stride cycles, and `WPOS_ALT_P2` on non-`TOP8` $B$ or strides outside `[29..54]`.

# Four Brand-New Non-Affine Deck-Permutation Families (`2D Grid/Torus`, `Feistel/XOR/LFSR`, `Exp/DLog g^x mod 83`, & `Physical Overhand/Klondike/Josephus/Triple-Cut` across `K=27 Plain`, `PRE-STEP`, `K=29`, `K=31`, & Format-Free `ZFREE`: `607,316/607,316 = 100.0000%` NO, `0` CAP) (`N1763`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Motivation, Model, & Calibration
- **Motivation:** Our Universal $\text{AGL}(1, 83)$ Impossibility Theorem (`N1759`) proves every transitive transition group compatible with Cluster-1 must be strictly **non-affine** (generating $A_{83}$ or $S_{83}$). This sweep exhaustively tests **`4,978` unique non-rotation non-affine `B`s** across four distinct physically and computationally natural families:
  1. **`2D_GRID` (`965` unique `B`s):** `9x9+2`, `8x10+3`, `10x8+3`, `7x11+6`, `11x7+6`, `6x13+5`, `13x6+5`, `9x8+11`, `8x9+11`, `7x12-1` (transpose, snake, torus shifts, diagonal shears, flips, 90°/270° rotations, spiral readout, ragged `k`-col snake for `k=2..41`).
  2. **`FEISTEL_XOR_LFSR` (`1,372` unique `B`s):** Format-preserving cycle-walked `7`-bit XOR (`m=1..127`), bit-reversal, bit-rotations, 3-round unbalanced `(3,4)`-bit Feistel networks + inverses, and `16` primitive degree-7 LFSRs iterated `k=1..15` steps.
  3. **`DLOG_EXP_QR` (`1,577` unique `B`s):** All `40` primitive roots of $\mathbb{F}_{83}^*$ ($x \mapsto g^x \bmod 83$, shifted $g^{x+c} \bmod 83$, and discrete-log inverses $\text{dlog}_g(x)$), quadratic-residue splits/interleaves, and 2-piece non-affine maps.
  4. **`PHYSICAL` (`1,064` unique `B`s):** Classic real-world physical card shuffles not in `CAT43` — Overhand/Strip (`c=2..41`), Milk/Klondike powers `1..9`, Australian Down-Under & Josephus deals (`k=1..41`), Triple-Cuts, and Partial-Riffles (`m=5..41`).
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `2-Class` XGAK (`U_0 = R^s`, `U_1 = B`), `cap=150k` (`200k` for `ZFREE`), across `K=27` Plain (`32` strides), `K=27` `PRE-STEP` (`32` strides), `K=29` Finnish (`26` strides), `K=31` Punct (`22` strides), and `K=27` Format-Free `ZFREE` (`no_adj=False, max_wlen=99, max_adj_trig=3`, `10` core strides).
- **Calibrations (4/4 PASS):**
  1. `CALIB1 2DGRID_TR K27 PL`: `status=1`.
  2. `CALIB2 FEIST3 K27 PR`: `status=1`.
  3. `CALIB3 EXP_DLOG K29 PL`: `status=1`.
  4. `CALIB4 KLONDIKE DUAL` (double-space + 15-letter word): `strict=0, zfree=1`.

## Results (`1,594.3s` total)

| Family (`#B`) | `K=27` Plain | `K=27` `PRE` | `K=29` Fin | `K=31` Punct | `K=27` `ZFREE` | Family Total (`100%` NO, `0` CAP) |
|---|---:|---:|---:|---:|---:|---:|
| `2D_GRID` (`965`) | 30,880 | 30,880 | 25,090 | 21,230 | 9,650 | **117,730 / 117,730** |
| `FEISTEL_XOR_LFSR` (`1,372`) | 43,904 | 43,904 | 35,672 | 30,184 | 13,720 | **167,384 / 167,384** |
| `DLOG_EXP_QR` (`1,577`) | 50,464 | 50,464 | 41,002 | 34,694 | 15,770 | **192,394 / 192,394** |
| `PHYSICAL` (`1,064`) | 34,048 | 34,048 | 27,664 | 23,408 | 10,640 | **129,808 / 129,808** |
| **Grand Total (`4,978`)** | **159,296** | **159,296** | **129,428** | **109,516** | **49,780** | **607,316 / 607,316 (100.0000%)** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion within the stated Cluster-1 `2-Class` XGAK model (`U_0 = R^s`, `U_1 = B`, arbitrary $P_0 \in S_{83}$) across all `4,978` non-affine `B`s and all `5` modes (`Plain`, `PRE-STEP`, `K=29`, `K=31`, `ZFREE`).
- Reopen for `>= 3`-Class (swept next), `K > 31`, `OMIT_PREV` small strides, multi-pass compositions of these families, or arbitrary unstructured `B`.

# `N1803` — Non-Rotation Letter-Step `U_0` Across All Major 2-Class & Multi-State Automata (`AGL(1,83)` Reversal/Doubling, `NA26 o R^s`, Bidirectional `M=2`, Period-5, Word-Length-Cut, & Direct `NA26` under `OMIT_PREV`)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6` + `E1` + `W1[63:93)`), `K=27`, `no_adj=True`, `max_wlen=12`, zero `d=0,3,8` pinning, cap=`200,000` nodes/rule.
- **Exact Zero-Repeat Non-Rotation `U_0` Catalog:**
  - `ZR_AGL53`: ALL `53` exact zero-repeat non-rotation affine operators $x \mapsto (a x + b) \bmod 83$ ($a \in \{2, 41, 42, 81, 82\}$, including all `30` Deck-Reversal+Cut $x \mapsto (-x + b) \bmod 83$ and doubling/halving maps). Paired with non-affine Space shuffles $B \in B300$, $\langle U_0, B \rangle \not\subseteq AGL(1, 83)$.
  - `ZR_NA370`: ALL `370` exact zero-repeat non-affine letter-step operators (`184` $B_{\text{let}} \circ R^s$ + `186` $R^s \circ B_{\text{let}}$ across `11` unique `NA26` families).
  - `ZR_NA33` / `FLAG15`: `33` flagship non-affine `U_0` (`3` per all `11` families) and `15` flagship non-rotation `U_0` (`5` `AGL` + `10` `NA26` families).
  - Direct unshifted `NA26` (`26` shuffles with ZERO rotation) under Shift-Down `OMIT_PREV_PLAINTEXT` (`ord=[0..25], sp={0}`).
- **Falsifier:** Any `SAT` (`status=1`) rule is printed immediately and independently audited.

## Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
1. `CALIB1 NONROT_AGL_REV_PL` (Deck Reversal+Cut `AGL_82_56`, Space=`MONGEAN_0`, Plain): `status=1` (PASS)
2. `CALIB2 NONROT_NA_PRE` (zero-repeat non-affine `U_0`, Space=`MILK_FWD`, `PRE-STEP`): `status=1` (PASS)
3. `CALIB3 BIDIR_TOG2_NONROT` ($M=2$ Space-Toggled `{U_0, U_0^{-1}}`, `U_0=(2x+b)%83`, Space=`MONGEAN_0`): `status=1` (PASS)
4. `CALIB4 OMIT_DIRECT_NA26` (Shift-Down `OMIT_PREV`, direct unshifted `U_0=MONGEAN_0`, Space=`MILK_FWD`): `status=1` (PASS)

## Exact Results (`219.4s` total)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1A_ZR_AGL53_B300_PL` | ALL `53` zr `AGL(1,83)` ($a \ge 2$) $\times$ `B300` (Plain) | 15,900 | 15,900 | **100.00%** | 0 | **0** | 39.9s |
| `P1A_ZR_AGL53_B300_PRE` | ALL `53` zr `AGL(1,83)` ($a \ge 2$) $\times$ `B300` (`PRE-STEP`) | 15,900 | 15,900 | **100.00%** | 0 | **0** | 14.6s |
| `P1B_ZR_NA370_NA26_PL` | ALL `370` zr `NA26 o R^s` / `R^s o NA26` $\times$ `NA26` (Plain) | 9,620 | 9,620 | **100.00%** | 0 | **0** | 9.1s |
| `P1B_ZR_NA370_NA26_PRE` | ALL `370` zr `NA26 o R^s` / `R^s o NA26` $\times$ `NA26` (`PRE-STEP`) | 9,620 | 9,620 | **100.00%** | 0 | **0** | 9.9s |
| `P1C_ZR_NA33_B300_PL` | `33` flagship zr non-affine `U_0` $\times$ `B300` (Plain) | 9,900 | 9,900 | **100.00%** | 0 | **0** | 10.0s |
| `P1C_ZR_NA33_B300_PRE` | `33` flagship zr non-affine `U_0` $\times$ `B300` (`PRE-STEP`) | 9,900 | 9,900 | **100.00%** | 0 | **0** | 10.1s |
| `P2_TOG2_BIDIR_NONROT` | $M=2$ Space-Toggled `{U_0, U_0^-1 / U_0 o R^41}`, `{U_0, R^28}`, `{U_0, R^41}` (`86 x 3 x NA26` + `15 x 3 x B300`) | 20,208 | 20,208 | **100.00%** | 0 | **0** | 16.1s |
| `P3A_P5_SPACE_NONROT` | `15` flagship non-rot `U_0` $\times$ Period-5 Space (`NOITA/MAGIC/01234`) $\times$ `B300` | 13,500 | 13,500 | **100.00%** | 0 | **0** | 36.4s |
| `P3B_WLEN_SP_NONROT` | `15` flagship non-rot `U_0` $\times$ Word-Length-Cut Space $B \circ R^{c \cdot wl}$ ($c \in \{1,2,41\}$) $\times$ `B300` | 13,500 | 13,500 | **100.00%** | 0 | **0** | 35.0s |
| `P4A_OMIT_DIRECT_NA26_B300` | `OMIT_PREV` Direct unshifted `U_0 in NA26` $\times$ `B300` | 7,800 | 7,797 | 99.96% | 0 | 3 | 7.9s |
| `P4B_OMIT_BIDIR_NA26_B300` | `OMIT_PREV` $M=2$ Bidirectional `{U_0, U_0^-1}` (`NA26`) $\times$ `B300` | 7,800 | 7,797 | 99.96% | 0 | 3 | 6.5s |
| **Grand Total** | **All 11 Non-Rotation `U_0` Slices** | **133,648** | **133,642** | **99.9955%** | **0** | **6** | **219.4s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):** `133,642` exact `NO` rules across the 11 non-rotation `U_0` slices (`118,048 / 118,048 = 100.0000%` across all `9` standard `K=27` slices with `0` CAP!).
- **UNKNOWN (not excluded):** `6` `OMIT_PREV` rules (`3` in `P4A`, `3` in `P4B`) that reached `cap=200k` (likely `U_0 = B` degenerate / commuting pairs).
- **Revisit:** Reopen the `6` `OMIT_PREV` CAPs at higher cap (`2M+`), or test non-catalog arbitrary $U_0 \in S_{83}$, `no_adj=False`, `K != 27`, or non-right-action mechanisms.

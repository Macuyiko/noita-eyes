# `N1804` — Word-Length-Threshold & Parity Dual Space Shuffles, Within-Word Position-Clocked Letter-Stride `s[wl]`, & Finnish `K=29` / `K=30, 32` State Machines

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6` + `E1` + `W1[63:93)`), `no_adj=True`, `max_wlen=12`, zero `d=0,3,8` pinning, cap=`200,000` nodes/rule.
- **Three 0%-Prior-Coverage Dimensions:**
  1. **Word-Length-Threshold & Parity Dual Space Shuffles (`K=27`, `78,016` rules):** Skip-short (`wl < L -> R^s`, `wl >= L -> B`) & skip-long (`wl <= L -> B`, `wl > L -> R^s`) for $L \in \{2..6\}$ (Plain + `PRE-STEP`), plus Odd/Even (`wl % 2`) & Short/Long (`wl <= 3` vs `>= 4`) dual shuffles across `B300` and all `NA26 x NA26`.
  2. **Within-Word Position-Clocked Letter-Stride `s[wl]` (`K=27`, `36,600` rules):** Accelerating/decelerating strides $s[wl] = (s_0 + c \cdot wl) \bmod 83$, word-initial stride jumps ($s[0] \ne s_{\text{body}}$), and within-word periodic Vigenere strides $s[wl \bmod M]$ ($M=2..5$, Plain + `PRE-STEP`), resetting to `wl=0` on Space.
  3. **Finnish `K=29` (`A-Z + Ä,Ö + Space`, `ord=[1..28]`) & Punctuated `K=30, 32` State Machines (`18,900` rules):** $M=2..4$ Space-Toggled, Period-5 Space (`NOITA/MAGIC/01234`), Word-Length-Cut $B \circ R^{wl}$, and Skip-Short (`wl >= 4`) across `B300`.
- **Falsifier:** Any `SAT` (`status=1`) rule is printed immediately and independently audited.

## Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
1. `CALIB1 WLEN_SKIP_SHORT4` (`wl < 4 -> R^28`, `wl >= 4 -> MONGEAN_0`, `K=27`): `status=1` (PASS)
2. `CALIB2 WLEN_PARITY_DUAL` (`wl%2==0 -> MONGEAN_0`, `wl%2==1 -> MILK_FWD`, `K=27`): `status=1` (PASS)
3. `CALIB3 WPOS_ACCEL_STRIDE` ($s[wl] = 28 + 2 \cdot wl$, `Space = MONGEAN_0`, `K=27`): `status=1` (PASS)
4. `CALIB4 FINNISH_K29_TOG2` (`K=29` using letters `27, 28`, $M=2$ `{s=30, s=41}`, `MILK_FWD`): `status=1` (PASS)

## Exact Results (`341.8s` total — ALL `15/15` Slices = `100.00%` Exact `NO`, `0` CAP!)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1A_WLEN_SKIP_B300_PL` | Skip-Short & Skip-Long ($L \in \{2..6\}$) $\times$ `B300` $\times$ `8s` (Plain) | 24,000 | 24,000 | **100.00%** | 0 | 0 | 36.8s |
| `P1A_WLEN_SKIP_B300_PRE` | Skip-Short & Skip-Long ($L \in \{2..6\}$) $\times$ `B300` $\times$ `8s` (`PRE-STEP`) | 24,000 | 24,000 | **100.00%** | 0 | 0 | 20.6s |
| `P1B_WLEN_PARITY_DUAL` | Odd/Even (`wl%2`) & Short/Long (`<=3` vs `>=4`) Dual (`B300` + `NA26xNA26`) $\times$ `8s` | 30,016 | 30,016 | **100.00%** | 0 | 0 | 38.3s |
| `P2A_WPOS_ACCEL_AND_JUMP` | Within-Word Accelerating (`54` scheds) + Init-Jump (`20` pairs) $\times$ `B300` | 22,200 | 22,200 | **100.00%** | 0 | 0 | 62.7s |
| `P2B_WPOS_VIG_M2..5_PL` | Within-Word Periodic Vigenere `s[wl%M]` (`24` pats, $M=2..5$) $\times$ `B300` (Plain) | 7,200 | 7,200 | **100.00%** | 0 | 0 | 23.3s |
| `P2B_WPOS_VIG_M2..5_PRE` | Within-Word Periodic Vigenere `s[wl%M]` (`24` pats, $M=2..5$) $\times$ `B300` (`PRE-STEP`) | 7,200 | 7,200 | **100.00%** | 0 | 0 | 28.7s |
| `P3_FINNISH_K29_*` | Finnish `K=29` (`TOG2..4` `1,800` + `P5_SPACE` `2,700` + `WLEN_SKIP` `1,800`) $\times$ `B300` | 6,300 | 6,300 | **100.00%** | 0 | 0 | 80.0s |
| `P3_K30_PUNCT_*` | Punctuated `K=30` (`TOG2..4` `1,800` + `P5_SPACE` `2,700` + `WLEN_SKIP` `1,800`) $\times$ `B300` | 6,300 | 6,300 | **100.00%** | 0 | 0 | 6.6s |
| `P3_K32_PUNCT_*` | Punctuated `K=32` (`TOG2..4` `1,800` + `P5_SPACE` `2,700` + `WLEN_SKIP` `1,800`) $\times$ `B300` | 6,300 | 6,300 | **100.00%** | 0 | 0 | 8.1s |
| **Grand Total** | **All 15 Slices** | **133,516** | **133,516** | **100.0000%** | **0** | **0** | **341.8s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):** All `133,516 / 133,516 (100.0000%)` rules across the 15 slices above (`0` `SAT`, `0` `CAP`).
- **Revisit:** Reopen for `no_adj=False`, `K > 32` or `K < 27`, `OMIT_PREV`, non-catalog arbitrary $B \in S_{83}$, or non-right-action mechanisms.

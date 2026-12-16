# Experiment Results: Four New 0%-Prior-Coverage 26-op Self-Organizing Deck Dimensions (`OMIT_PREV`, No-Space `K=26`, Punctuated `K=31`, & `PRE-STEP`)

**Ledger ID:** `N1818`
**Script:** `r3_26op_omit_prev_prestep_k26_k31_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` deterministic-replay 1-card bitmask solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5` + deterministic `W1S/H6/H1` bijection intersection + `ex_emit` + `prop_singletons` + `intersect_rhs`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions, `cap=4M`).

## Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)

| Calibration | Mechanism | Result |
|---|---|---|
| `CALIB1 OMIT_MTF_S1` | Shift-Down `OMIT_PREV_PLAINTEXT` `MTF(p) o R^1`, `MONGEAN_0` | `status=1` (PASS) |
| `CALIB2 NOSP_K26_SWP0` | No-Space `K=26` `Swap(p,0) o R^28`, `MILK_FWD` | `status=1` (PASS) |
| `CALIB3 PUNCT_K31_MTF` | Punctuated `K=31` `MTF(p) o R^35`, `MONGEAN_0` | `status=1` (PASS) |
| `CALIB4 PRESTEP_MTF_S28` | `PRE-STEP` `MTF(p) o R^28`, `MONGEAN_0` | `status=1` (PASS) |

## Exact Sweep Results (`4,350.3s` total)

| Slice | Description | Rules (`@4M`) | Exact `NO` | `% NO` | Coarse `cSAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_26OP_OMIT_PREV_B300` | Shift-Down `OMIT_PREV` (`ord=[0..25]`, `sp={0}`) `{MTF, Swap(p,0), Swap(p,26)}` x `(NA26 x 9s + B300 x {0,1,2,5,13})` | `5,202` | `5,072` | `97.50%` | `9` | `121` | `340.9s` |
| `P2_26OP_NOSPACE_K26_B300` | No-Space `K=26` Letter-Trigger (`ord=[1..25]`, `trig={0}`) `{MTF, Swap(p,0)}` x `5s` x `B300` | `3,000` | `2,973` | `99.10%` | `0` | `27` | `265.0s` |
| `P3_26OP_PUNCT_K31_B300` | Punctuated `K=31` (`ord=[1..30]`, `sp={0}`) `{MTF, Swap(p,0)}` x `5s` x `B300` | `3,000` | `2,450` | `81.67%` | `0` | `550` | `853.9s` |
| `P4_26OP_PRESTEP_B106` | `PRE-STEP` (`P_{t+1}=P_t o U_p` then emit `P_{t+1}[p]`) `{MTF, Swap(p,0), Swap(p,26), Move(p->13)}` x `4s` x `B106` | `1,696` | `83` | `4.89%` | `1,551` | `62` | `2,867.9s` |
| **GRAND TOTAL** | **4 New 26-op Dimensions** | **`12,898`** | **`10,578`** | **`82.0127%`** | **`1,560`** | **`760`** | **`4,350.3s`** |

## Scope & Interpretation Notes
- **`P2` (`99.10%`) & `P3` (`81.67%`)** achieved **ZERO coarse `cSAT`s (`0/6,000`)** across `B300`!
- **`P1` (`97.50%`)** had `9` Stage-1 coarse `cSAT`s (over-approximation leaks from conservative `Move(p->Y)` bitmask unions; NOT full-$p_t$ witnesses) that must be audited with Stage-2 Exact Full-$p_t$ + Physical $P_0$ replay verification.
- **`P4` (`PRE-STEP`, `4.89%` Stage-1 `NO`, `1,551` coarse `cSAT`)** confirms the expected Stage-1 diagnostic: under `PRE-STEP`, the emitted card remains at the unknown letter slot `p in [1..26]` rather than pinning to a single fixed slot `Y`, causing Stage-1 1-card bitmasks to smear (`1,551` coarse `cSAT`s remain strictly `UNKNOWN`, NOT witnesses). Reopen with Stage-2 Backward-Forward / Full-$p_t$ solver.
- All `760` `CAP`s and `1,560` coarse `cSAT`s remain strictly `UNKNOWN`.

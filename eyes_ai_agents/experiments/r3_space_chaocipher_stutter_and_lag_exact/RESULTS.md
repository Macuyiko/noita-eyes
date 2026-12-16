# Experiment Results: 23.65-Million-Rule Space-Triggered Chaocipher (`U_L(p) = R^p o N`, `U_sp = B`) Exact `lag1`/`lag2`/`lag3` & Stutter-Endpoint Census

**Ledger ID:** `N1819`
**Script:** `r3_space_chaocipher_stutter_and_lag_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Direct Corpus Facts Verified:** `1,027` body cells have `lag1 = 0`, `lag2 = 5`, `lag3 = 9`, and 1-step stutter endpoint `E4/E5[28] = (4, 59)`.

## Model & Tier-2 Stutter-Endpoint Theorem
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, $K = 27$ (Space `0`, Letters `1..26`):
  - Letter (`p_t in [1..26]`): emit `c_t = P_t[p_t]`, update `P_{t+1} = P_t o R^{p_t} o N` (fixed destination slot `s* = N^{-1}(0)`).
  - Space (`p_t = 0`): emit `c_t = P_t[0]`, update `P_{t+1} = P_t o B` (fixed destination slot `b* = B^{-1}(0)`).
- **Tier-2 Exact 1-Step `E4/E5[28]` Characterization Theorem:** Under exact 1-step deck resync `P_{29,E4} == P_{29,E5}` with unequal CT `E4/E5[28] = (4, 59)`, both `(L, L)` (`P_29[s*] = 4 != 59`) and `(S, S)` (`P_28[0] = 4 != 59`) are algebraically impossible. Hence 1-step resync holds **if and only if `B = R^{p*} o N` for some `p* in [1..26]`** — algebraically excluding `100.00%` of all `83! - 26` non-matching Space shuffles `B` for every `N in S_83`, while showing how Space-Triggered Chaocipher *bypasses* the Uniform Chaocipher Tier-2 theorem (`N1814`) on the exact `26`-branch subfamily `B = R^{p*} o N`.

## Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)

| Calibration | Verification | Result |
|---|---|---|
| `CALIB1 RESYNC_E4E5_28` | `N = MONGEAN_0 o R^{30}`, `B = R^7 o N`: `c_sp=30 != c_let7=75`, `P_next` identical | **PASS** |
| `CALIB2 IMPOSS_LAG2_SIM` | `N = R^{55}`, `B = R^{56}`: `ex_l2=1`, `is_resync=1`, `5,000`-cell random sim has `lag2=0` | **PASS** |
| `CALIB3 SURV_ZFREE_SIM` | `N = MONGEAN_0`, `B = R^1 o N`: survives `T1B_ZF`, `5,000`-cell sim has `l1=0, l2=44, l3=45` | **PASS** |
| `CALIB4 GEN_NONRESYNC` | `N = R^{55}`, `B = MILK_FWD`: `is_resync=0`, `0/26` 1-step resyncs | **PASS** |

## Exact Census Results (`8.78s` total, `0` CAPs)

### Part 1: Resync-Compatible Subfamily `B = R^{p*} o N` (`903,953` `N1814` `N`'s x ALL `26` `p* in [1..26]` = `23,502,778` rules)

| Slice | Rules | Tier 1A (`lag2/lag3` alone) | Tier 1B (`+lag1=0`, `no_adj`) | Tier 1B `ZFREE` (`no_adj=False`) | `[lag2, lag3]` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1A_AGL83_x26` *(also 100% excl. `N1759`)* | `176,956` | `518` (`0.29%`) | `95,773` (`54.12%`) | `97,229` (`54.95%`) | `[497, 30]` | `2.46s` |
| `P1B_BYRNE_MOVE_x26` | `14,687,348` | `2,649,245` (`18.04%`) | `9,017,378` (`61.40%`) | `9,021,772` (`61.43%`) | `[2,624,024, 53,929]` | `1.85s` |
| `P1C_BYRNE_SWAP_x26` | `7,343,674` | `1,079,446` (`14.70%`) | `4,356,063` (`59.32%`) | `4,359,001` (`59.36%`) | `[1,070,152, 19,549]` | `1.58s` |
| `P1D_B300_ROT_x26` | `1,294,800` | `23,641` (`1.83%`) | `712,628` (`55.04%`) | `722,651` (`55.81%`) | `[23,426, 354]` | `1.49s` |
| **PART 1 TOTAL** | **`23,502,778`** | **`3,752,850` (`15.97%`)** | **`14,181,842` (`60.34%`)** | **`14,200,653` (`60.42%`)** | — | **`7.38s`** |

### Part 2: General Space-Triggered Pairs `(N, B)` (`500 N` [`B300` + `200` Byrne] x `300 B` [`B300`] = `150,000` pairs)

| Slice | Pairs | Tier 1A (`lag2/lag3`) | Tier 1B (`+lag1=0`) | Tier 1B `ZFREE` | Tier 2 (`E4/E5[28]` excl.) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `P2_GEN_500Nx300B` | `150,000` | `3,121` (`2.08%`) | `80,736` (`53.82%`) | `99,708` (`66.47%`) | **`149,977 / 150,000` (`99.98%`)** | `0.92s` |

## Scope & Revisit Condition
- **Tier 1A** uses ONLY observed `lag2 = 5` and `lag3 = 9` (zero `lag1`, `no_adj`, prose, isomorph, or stutter assumptions).
- **Tier 1B / 1B_ZF** adds structural `lag1 = 0` (`s* >= 27`, `b* in {0} U [27..82]` or `b* >= 27`).
- **Tier 2** is conditional on exact 1-step deck resync at `E4/E5[28] = (4, 59)`.
- Remaining Tier 1B survivors (`9,320,936` resync-compatible rules, `0` of which are witnesses) require a non-smearing Cluster-1 (`H5/W1S/H1/H6`) solver or 2-wheel extension.

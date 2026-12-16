# Experiment Results: First-Ever 4-Class Right-Action Deck Ciphers (`FREQ4`, `ALPH3`, `MOD3`, `QWERTY`) with Exact Mod-83 Net-Sum `E1`-Anagram Union

**Ledger ID:** `N1824`
**Script:** `r3_4class_anag_freq_alph_mod3_qwerty_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Arbitrary unknown initial deck $P_0 \in S_{83}$, $K = 27$ (`Space = 0`, letters `1..26` partitioned into 3 disjoint classes with commuting moves $R^{s_0}, R^{s_1}, R^{s_2}$ and Space shuffle $B \in \text{NA26}$), Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), exact mod-83 net-sum `E1`-anagram union at `privW` and `d=4..7` (sound even for different-multiset arithmetic progressions!), bracketed `d=0, 3, 8`, `no_adj=True`, `max_wlen=12`, **ZERO artificial per-class consecutive-run limits**.

## Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`2/2` PASS)

| Calibration | Planted Setup | Result |
|---|---|---|
| `CALIB1_4C_FREQ4_AP_DIFFMS` | `FREQ4`, AP `(28, 35, 42)`, `FARO_OUT`, **different multiset** on `E1` vs `W1` (`(1,2,1)` vs `(2,0,2)`, same mod-83 sum!) | **`status=1` (PASS)** |
| `CALIB2_4C_ALPH3_NONAP` | `ALPH3`, Non-AP `(27, 37, 50)`, `MONGEAN_0`, anagrammed `E1` | **`status=1` (PASS)** |

## Exact Results (`5,807.0s` total, `ZERO SAT`)

| Slice | Partition & Stride Set | Rules | Cap | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1A_4C_FREQ4_AP_NA26` | `FREQ4` (`V5 / TNSHRDL / Rare14`), `62` AP triples x `NA26` | `1,612` | `4M` | `167` | `10.36%` | `0` | `1,445` | `1,085.2s` |
| `P2A_4C_ALPH3_AP_NA26` | `ALPH3` (`A..I / J..R / S..Z`), `62` AP triples x `NA26` | `1,612` | `4M` | `457` | `28.35%` | `0` | `1,155` | `980.3s` |
| `P3A_4C_MOD3_AP_NA26` | `MOD3` (`p%3 in {1,2,0}`), `62` AP triples x `NA26` | `1,612` | `4M` | `350` | `21.71%` | `0` | `1,262` | `1,081.2s` |
| `P4A_4C_QWERTY_AP_NA26` | `QWERTY` (`Top / Home / Bottom`), `62` AP triples x `NA26` | `1,612` | `4M` | `146` | `9.06%` | `0` | `1,466` | `1,191.6s` |
| `P1B_4C_FREQ4_NONAP_T8` | `FREQ4`, `12` Non-AP triples x `TOP8` | `96` | `20M` | `0` | `0.00%` | `0` | `96` | `354.9s` |
| `P2B_4C_ALPH3_NONAP_T8` | `ALPH3`, `12` Non-AP triples x `TOP8` | `96` | `20M` | `45` | `46.88%` | `0` | `51` | `316.8s` |
| `P3B_4C_MOD3_NONAP_T8` | `MOD3`, `12` Non-AP triples x `TOP8` | `96` | `20M` | `18` | `18.75%` | `0` | `78` | `398.9s` |
| `P4B_4C_QWERTY_NONAP_T8` | `QWERTY`, `12` Non-AP triples x `TOP8` | `96` | `20M` | `0` | `0.00%` | `0` | `96` | `347.9s` |
| **GRAND TOTAL** | **4 New 4-Class Partitions (AP + Non-AP)** | **`6,832`** | — | **`1,183`** | **`17.32%`** | **`0`** | **`5,649`** | **`5,807.0s`** |

## Scope & Revisit Condition
- First-ever exact arbitrary-$P_0$ 4-Class right-action deck cipher baseline (`0` SAT across all `6,832` rules; note all affine $B \in AGL(1, 83)$ are already 100% universally excluded by `N1759` for ANY class count).
- Balanced 3-way splits (`ALPH3` `28.35%` AP / `46.88%` Non-AP, `MOD3` `21.71%` AP / `18.75%` Non-AP) close fastest because each class mask has only `8–9` slots out of `83`; unbalanced `FREQ4` (`Rare14` has `14` slots) and `QWERTY` (`Top` has `10` slots) with zero class-run limits cap more often at `4M`.
- All `5,649` CAPs remain strictly `UNKNOWN`; reopen with tighter `H5`-pruning / realistic class-run bounds or `W1S`-first solver.

# N1536: High-Cap (`cap=3M`) Balanced `4-Class` XGAK Closure & New Partitions (`FREQ3`, `PHON3`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ commuting Balanced `4-Class` XGAK (`U_0=R^{s0}, U_1=R^{s1}, U_2=R^{s2}, U_sp=B`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), bracketed `E1/W1` boundary spaces (`d=0,3,8`), `max_wlen=12`, `node_cap=3,000,000` (`6x` `N1534`), across `TOP4` flagship `B` (`MONGEAN_0, FARO_OUT, REV, PILES_3_FWD`) x `6` natural `(s0,s1,s2)` triples (`(s,0,2s), (s,0,-s), (s,2s,3s), (s,-s,2s), (s,s+1,s+2), (0,s,2s)`) x `28` base strides (`[29..54] U {27, 56}`) = `672` rules x `6` partitions = `4,032` rules (`941.1s`):
  1. `BAL4_THIRDS_3M`: `{A-I(9), J-R(9), S-Z(8), Space}` (`r_max=(4,4,4)`).
  2. `BAL4_QWERTY3_3M`: `{TopRow(10), HomeRow(9), BotRow(7), Space}` (`r_max=(4,4,4)`).
  3. `BAL4_MOD3_3M`: `{p%3==1(9), p%3==2(9), p%3==0(8), Space}` (`r_max=(4,4,4)`).
  4. `BAL4_VOW_COM_3M`: `{Vowels(5), CommonCons(10), RareCons(11), Space}` (`r_max=(3,4,4)`).
  5. `BAL4_FREQ3_3M` (NEW): `{ETAOIN(6), SHRDLU(6), REST(14), Space}` (`r_max=(4,4,4)`).
  6. `BAL4_PHON3_3M` (NEW): `{Vowels(5), LiqNas(6: lmnrwy), Obstruents(15), Space}` (`r_max=(3,4,4)`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB BAL4_FREQ3 s27 FO` (`s=(27,0,54)`): **`status=1`** (PASS)
- `CALIB BAL4_PHON3 s35 FO` (`s=(35,70,22)`): **`status=1`** (PASS)

## Results
| Partition | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time | Prior `N1534` (`500k`) |
|---|---:|---:|---:|---:|---:|---:|
| `BAL4_THIRDS_3M` | 672 | 556 (82.74%) | 0 | 116 | 210.1s | 31.73% |
| `BAL4_QWERTY3_3M` | 672 | 490 (72.92%) | 0 | 182 | 142.7s | 25.00% |
| `BAL4_MOD3_3M` | 672 | 541 (80.51%) | 0 | 131 | 137.6s | 35.90% |
| `BAL4_VOW_COM_3M` | 672 | 495 (73.66%) | 0 | 177 | 138.6s | 24.36% |
| `BAL4_FREQ3_3M` (NEW) | 672 | 507 (75.45%) | 0 | 165 | 175.6s | — |
| `BAL4_PHON3_3M` (NEW) | 672 | 529 (78.72%) | 0 | 143 | 136.5s | — |
| **Total (`N1536`)** | **4,032** | **3,118 (77.33%)** | **0** | **914** | **941.1s** | — |

## Scope Boundaries / Revisit Conditions
- `914` `CAP` rules remain `UNKNOWN` (not excluded).
- Unbracketed `d=0,3,8`, higher class run lengths, non-`TOP4` `B`, uncoupled `(s0,s1,s2)` triples outside the `6` natural families, non-commuting 4-Class, and arbitrary partitions remain outside scope.

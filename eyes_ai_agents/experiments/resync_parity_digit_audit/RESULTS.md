# N1045: Re-Sync Breakage, Four-Way Overlap, Shift-Parity Scan, and Base-5 Digit Audit

Sole canonical corpus: `data/corpus.json` (`1,036` symbols; zero-based, header-inclusive, half-open intervals; retrospective descriptive analysis of already-exposed data; no plaintext, key, or p-value claimed). All four synthetic calibrations pass, and an independent auditor (`check.py`, without importing `run.py`) verifies all hashes, flank skips, overlap maps, parity scans across `data/corpus.json` and all 32 `N770` controls, orientation histograms, and 1,000 global-relabeling base-5 controls (`AuditSHA256=b2f6326138baea45011719ffd62ccc430d2860948560ec5f96b315e38f4868fb`).

## Part A: Boundary Breakage & Modular Block Alignment

Skipping the single breaking cell immediately outside each flank of the registered windows yields a sharp split between `H3`/`H5`/`H1` and `H2`:

| Window | Core (`L, D, R`) | Left break (`pos_a/pos_b`) | Left skip-1 (`cont_len`, `delta_R`) | Right break (`pos_a/pos_b`) | Right skip-1 (`cont_len`, `delta_R`) |
|---|---|---|---|---|---|
| `H3` (`E4[68:102)~W4[71:105)`) | `34, 27, 7` | `67/70` (`26->26`, conflict `26->21`) | `0, 0` | `102/105` (`67->14`, conflict `67->73`) | `0, 0` |
| `H5` (`W1[29:57)~E2[34:62)`) | `28, 21, 7` | `28/33` (`52->64`, conflict `48->64`) | `1, 0` | `57/62` (`28->10`, conflict `59->10`) | `1, 0` |
| `H1` (`E2[39:71)~E2[74:106)`) | `32, 26, 6` | `38/73` (`3->77`, conflict `61->77`) | `1, 0` | `71/106` (`4->54`, conflict `60->54`) | `1, 0` |
| `H2` (`E4[57:90)~E5[58:91)`) | `33, 30, 3` | **`56/57` (`79->19`, conflict `79->9`)** | **`7, 3`** | `90/91` (`26->73`, conflict `26->54`) | `0, 0` |
| `S` (`E1[33:50)~W1[33:50)`) | `17, 14, 3` | `32/32` (`0->0`, literal match) | `4, 2` (`[28:32)`) | `50/50` (`72->44`, conflict `44->44`) | `0, 0` |

- **`H3`, `H5`, and `H1` terminate sharply on both flanks** (`delta_R = 0`, at most 1 non-repeating cell past the break) — inconsistent with isolated 1-cell homophone/anti-double glitches.
- **`H2` has a 1-cell left-flank interruption:** skipping `E4[56]=79` vs `E5[57]=19` unlocks 7 consecutive compatible cells `E4[49:56) ~ E5[50:57)` adding `delta_R = 3` repeat checks (`68->30`, `45->34`, `47->7`), forming a **40-of-41-cell gapped deranged bijection (`R = 6`)** across `E4[49:90) ~ E5[50:91)` (which begins 7 cells after the last aligned `E4/E5` literal match at `pos 42`). Note that `N771` previously showed gapped `R >= 7` scans are not selective over controls, so this is a local boundary observation, not an independent proof of plaintext equality.
- **No fixed block modulus (`m in {2, 3, 4, 5}`):** Across all 13 literal prefix-divergence and burst-boundary positions (`3, 6, 10, 21, 25, 28, 29, 32, 33, 37, 38, 41, 50`), maximum residue shares are `0.54 (m=2)`, `0.38 (m=3)`, `0.46 (m=4)`, and `0.31 (m=5)`. Even on the 10 burst boundaries alone, `m=4` aligns only `6/10` (`raw_residues`: `0:2, 1:6, 2:2, 3:0`). Thus the two 4-cell divergence bursts in `E1/W1` do not reflect a global fixed 4-cell cipher block boundary.

## Part B: Four-Way `E1 / W1 / E2(early) / E2(late)` Overlap Chain

- Composing `H5` (`W1[29:57)~E2[34:62)`) with `H1` (`E2[39:71)~E2[74:106)`) on their 23-cell overlap yields `W1[34:57) ~ E2[74:97)` (shift `+40`, **even**): `D = 18`, **`R = 5`**, `0` fixed points, `0` cycles, one 5-node directed path (`64 -> 26 -> 42 -> 20 -> 30`) and 13 length-1 edges.
- Without skipping, this composed bijection extends 2 cells leftward to `W1[32:57) ~ E2[72:97)` (`L = 25, D = 20, R = 5`), then breaks sharply at `W1[31]=19` vs `E2[71]=4` (`19->23 != 4`, `skip1 delta_R = 0`), and breaks sharply on the right at `W1[57]=28` vs `E2[97]=5` (`59->5 != 28`, `skip1 delta_R = 0`).
- Replacing `W1` by `E1` on the 16-cell stutter overlap (`E1[34:50) ~ E2[74:90)`) remains a valid deranged bijection (`D = 13, R = 3`) and breaks sharply at `E1[50]=72` vs `E2[90]=72` (`skip1 = 0`).

## Part C: Even-Shift vs. Odd-Shift Parity Scan & Orientation Histogram

**Falsification of the odd-shift / triangle-orientation parity hypothesis:**
- **Orientation histogram TVD (even/upright vs. odd/inverted body positions, `n_even=511, n_odd=516`):** Actual TVD = `0.2839` (`max_count_diff = 15`), inside the 32 `N770` anchor-preserving Euler controls (`min = 0.2173`, `median = 0.2614`, `max = 0.2965`, `3/32 >= actual`).
- **Exact corpus-wide deranged isomorph scan excluding the anchored `E4/W4` offset-3 diagonal (`start >= 1`):**
  - **Even shift:** actual `max_R = 6`, `8` maximal windows with `R >= 5`, `2` with `R >= 6` vs. 32 `N770` controls `max_R` in `[1..4]` (`0/32 >= 6`, `0/32` have any `R >= 5`). Top even-shift windows:
    - `W1[33:63) ~ W1[63:93)` (`shift +30, L=30, D=24, R=6`; also `W1[34:64)~[64:94)`, `R=6`)
    - `W4[68:101) ~ E5[66:99)` (`shift -2, L=33, D=28, R=5`)
    - `W1[60:87) ~ E2[70:97)` (`shift +10, L=27, D=22, R=5`)
    - `W1[32:57) ~ E2[72:97)` (`shift +40, L=25, D=20, R=5`)
  - **Odd shift:** actual `max_R = 7`, `7` maximal windows with `R >= 5`, `4` with `R >= 6` vs. 32 `N770` controls `max_R` in `[1..4]` (`0/32 >= 7`, `0/32` have any `R >= 5`). Top odd-shift windows (excl. `E4/W4` `d=3`):
    - `H5`: `W1[29:57) ~ E2[34:62)` (`shift +5, L=28, D=21, R=7`)
    - `W4[34:67) ~ E5[33:66)` (`shift -1, L=33, D=27, R=6`)
    - `H1`: `E2[39:71) ~ E2[74:106)` (`shift +35, L=32, D=26, R=6`)
  - **Parity gap (`odd_max_R - even_max_R`):** Actual = `+1`, well inside the control distribution `[-1..+2]`.
  - Both parities show strong non-literal isomorph enrichment (`R=6` even, `R=7` odd) with zero separation between parities. The fact that the four historically registered windows (`H1, H2, H3, H5`) all had odd shifts is a selection artifact, not an upright/inverted orientation-parity cipher effect.

## Part D: Base-5 Quinary Digit-Level (`0..4`) Divergence Audit

**Falsification of direct base-5 digit-level perturbation** across 1,000 fixed-seed random global `0..82` relabelings (preserving every trigram-level repeat, burst, and isomorph while scrambling base-5 digits):

| Pair set (`n`) | Actual mean Hamming | Ctrl median (rank `<= actual` / 1000) | Actual `eq (d0, d1, d2)` | Max nonzero shift (ctrl median) | Opp-dir flip rate (ctrl median) |
|---|---:|---:|---|---:|---:|
| Burst pairs (`18`) | `2.389` | `2.333` (`669/1000`) | `5, 1, 5` (`0.28, 0.06, 0.28`) | `7` (`6`, `487 >=`) | `0.116` (`0.159`, `242 <=`) |
| `H3` edges (`27`) | `2.407` | `2.333` (`720/1000`) | `8, 7, 1` (`0.30, 0.26, 0.04`) | `8` (`9`, `903 >=`) | `0.154` (`0.154`, `502 <=`) |
| `H5` edges (`21`) | `2.238` | `2.333` (`278/1000`) | `6, 5, 5` (`0.29, 0.24, 0.24`) | `7` (`7`, `789 >=`) | `0.170` (`0.152`, `629 <=`) |
| `H1` edges (`26`) | `2.269` | `2.346` (`350/1000`) | `8, 5, 6` (`0.31, 0.19, 0.23`) | `9` (`9`, `511 >=`) | `0.169` (`0.151`, `671 <=`) |
| Pooled `H3+H5+H1` (`74`) | `2.311` | `2.351` (`365/1000`) | `22, 17, 12` (`0.30, 0.23, 0.16`) | `19` (`21`, `893 >=`) | `0.164` (`0.157`, `614 <=`) |

Every summary metric sits inside the bulk of random `0..82` relabelings. (The single lowest tail across 30 checks, `H3 eq_d2 = 1/27` at `23/1000`, disappears on pooling at `347/1000`.) The observed bursts and partial bijections show no evidence of acting on individual base-5 eye coordinates rather than on the `0..82` symbol alphabet.

## Verification & Scope
- Commands:
  - `uv run --no-project python -B experiments/resync_parity_digit_audit/run.py`
  - `uv run --no-project python -B experiments/resync_parity_digit_audit/check.py`
- `ResultSHA256=3c7e0d6081dceaa67b66f02865f4b19ffeddcb7fa8c10da8e98b662ad4de904d`
- `AuditSHA256=b2f6326138baea45011719ffd62ccc430d2860948560ec5f96b315e38f4868fb`
- Retrospective descriptive/structural audit on already-exposed `data/corpus.json`; no cipher family is broadly excluded, and no plaintext equality or key is claimed.

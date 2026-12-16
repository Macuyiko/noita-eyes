# N2269. Complete 166-orbit blind joint `(deck, trigger-subset)` SA recovery scan for arbitrary two-class moving swaps (`if p in T_sub: swap(p, p+D); rot(S)`)

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No language, head-layout, class-size,
or extra alignment assumptions.

## Model & exact symmetry reduction

An arbitrary unknown trigger subset `T_sub subset 0..81` (all $2^{82} \approx 4.84 \times 10^{24}$
subsets: empty, single-trigger, vowels, consonants, digits, uppercase,
Naugam-style two-class splits, or full set) triggers `swap(p, (p + D) % 82)`
before `rot(S)`:

```python
c = deck[p]
deck[p], deck[82] = deck[82], deck[p]
if p in T_sub:
    q = (p + D) % 82
    deck[p], deck[q] = deck[q], deck[p]
deck[:82] = deck[S:82] + deck[:S]
```

Odd unit scaling $u \in \mathbb{Z}_{82}^*$ maps $T_{\text{sub}} \mapsto u \cdot T_{\text{sub}}$
(preserving arbitrary subsets of `0..81`) and reduces all `81 * 82 = 6,642`
non-trivial `(D, S)` pairs losslessly to **166 canonical orbits** (`S=1, D=1..81`;
`S=2, D=1..81`; `S=41, D=1..2`; `S=0, D=1..2`), representing `6,642 * 2^82 = 3.21e28`
ciphers.

## Calibrated joint SA controls & 166-orbit scan

Exact `O(1)`-rotation Numba 9-panel decryptor jointly optimizing both the 82-card
initial active deck `d1` and the 82-bit trigger vector `trig[0..81]` via
simulated annealing minimizing `E(d1, trig) = 5.0 * bad_ties + 1.5 * k_used - 0.022 * sum(cnt[p]^2)`
(30% single-bit trigger flips, 10% targeted `±D` swaps, 60% random transpositions;
initial trigger densities 5%..80% across restarts). Budget: `24 x 1M = 24M`
full 9-panel evaluations per orbit (`4.416B` evaluations total including deep
follow-up, `1,784.1s`).

| Instance (`24 x 1M` identical budget) | `best_E` | `bt` (`min_bt`) | `K` | `sq` | Verdict |
|---|---:|---:|---:|---:|---|
| `K30_5TRIG_D3_S1` (`5` triggers, `D=3S`) | **`-2169.74`** | **`0`** (`0`) | **`30`** | `100,670` | Exact `bt=0` recovery |
| `K41_8TRIG_D3_S1` (`8` triggers, `D=3S`) | **`-1962.81`** | **`0`** (`0`) | **`41`** | `92,014` | Exact `bt=0` recovery |
| `K41_15TRIG_D13_S1` (`15` triggers, `S=1`) | **`-1996.20`** | **`0`** (`0`) | **`41`** | `93,532` | Exact `bt=0` recovery |
| `K41_20TRIG_D17_S2` (`20` triggers, `S=2`) | **`-2068.01`** | **`0`** (`0`) | **`41`** | `96,796` | Exact `bt=0` recovery |
| `K58_15TRIG_D5_S1` (`15` triggers, `S=1`) | **`-1717.62`** | **`0`** (`0`) | **`56`** | `81,892` | Exact `bt=0` recovery |
| `K60_25TRIG_D23_S2` (`25` triggers, `S=2`) | **`-1626.13`** | **`0`** (`0`) | **`60`** | `78,006` | Exact `bt=0` recovery |
| `NULL_WRONG_D` (same `S=1`, wrong `D=29`) | `-755.09` | `37` (`37`) | `81` | `48,254` | Mismatched null |
| `NULL_WRONG_DS` (wrong `D=29, S=2`) | `-625.16` | `40` (`26`) | `82` | `43,098` | Mismatched null |
| **Target best of all 166/166 orbits** | **`-804.48`** | `30` (`min 11`) | `81` (`min 78`) | `max 50,692` | **0/166 hits** (median `-657.19`) |

**Deep follow-up (`48 x 3M` steps = `144M` evals/orbit) on top 3 orbits:**
- `(D=49, S=1)`: `best_E = -816.16`, `bt = 29` (`min 23`), `K = 81`, `sq = 49,212` (`54.92s`).
- `(D=71, S=1)`: `best_E = -822.64`, `bt = 35` (`min 24`), `K = 82`, `sq = 50,938` (`53.91s`).
- `(D=18, S=1)`: `best_E = -769.16`, `bt = 45` (`min 22`), `K = 82`, `sq = 50,780` (`55.63s`).

Every target orbit remained **>800 energy units worse** than the weakest `K = 60`
(`25`-trigger, even-stride) planted control (`-1,626.13`, `bt = 0`), with no
zero-tie solution found across all 166 orbits.

## Scope limits

- Calibrated heuristic recovery scan, **NOT a formal deductive exclusion**.
- Sensitivity is established for Zipfian/natural-language IC (`K = 30..60`,
  5..25 arbitrary triggers, both odd and even strides). Flat/uniform or
  homophonic plaintexts (`sq <= 55,000`), multi-offset swaps (`D(p)` depending
  on `p`), post-rotation swaps, and formal deductive `K_min` proofs for `D != 41`
  remain open.

## Reproduction

```text
uv run --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_twoclass_offset_sa_scan.py
```

All input, script, and planted-key hashes plus all 166 orbit records are saved
in `experiments/hold2_twoclass_offset_sa_scan.json`.

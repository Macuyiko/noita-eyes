# Post-R3 generative discriminator screen (9 mechanisms)

Generative fingerprint evaluation of nine distinct, 100%-uniquely-reversible
mechanisms outside `K <= 41` single-trigger zero-homophony R3 (`16` fresh
continuous-prose planted corpora per model, `144` runs total; **no Eyes key
fitting**). Planted corpora use continuous English Grimm prose with the Eyes'
exact panel lengths, opening tree, `E1/W1` and `E4/E5` differing bursts,
Cluster-1 `H5`/`W1S`/`H1` repeats, and a Cluster-2 `N1132` 3-vs-4-vs-3
variable slot (`"a b"` / `"cat"` / `"four"`).

## Summary table (`16` fresh seeds each; all 144 runs verified 100% reversible & `lag 1 == 0`)

| Mechanism | `mean_IC34` | Med lags `1..4` | `lag2 < lag3` | `E1/W1[37:50)` exact / med re-sync | Full-valid `H5 / W1S / H1 / H3` | Med `E4/E5` kept (`N1132`) | Predeclared gate |
|---|---:|---|---:|---|---|---:|---|
| **Actual Eyes** | **`0.01165`** | **`[0, 5, 9, 26]`** | **Yes** | **Exact / `26`** | **Y / Y / Y / Y** | **`0.33`** | — |
| `M1_R1_HOMO83_PARITY` | `0.01119` | `[0, 5, 14, 7]` | `13/16` | `16/16` / `23` | `6 / 3 / 0 / 5` | `0.083` | FAIL |
| `M2_R1_HOMO83_ROT37` | `0.01157` | `[0, 11, 11, 15]` | `8/16` | `15/16` / `23` | `6 / 6 / 4 / 4` | `0.000` | FAIL |
| **`M3_OMIT_PREV_S1_K37`** | **`0.01320`** | `[0, 20, 19, 16]` | `6/16` | **`16/16` / `23`** | **`12 / 8 / 9 / 12`** | **`0.000`** | **PASS** |
| **`M4_OMIT_PREV_S37_K63`** | **`0.01148`** | **`[0, 7, 6, 8]`** | `6/16` | **`16/16` / `23`** | **`11 / 12 / 12 / 11`** | **`0.000`** | **PASS** |
| **`M5_OMIT_PREV_S1_K63`** | **`0.01346`** | `[0, 19, 14, 18]` | `7/16` | **`16/16` / `23`** | **`13 / 7 / 12 / 10`** | **`0.000`** | **PASS** |
| `M6a_TWO_TRIG_RARE_W` | `0.01117` | `[0, 11, 4, 10]` | `3/16` | `0/16` / `0` | `15 / 11 / 9 / 13` | `0.000` | FAIL |
| `M6b_TWO_TRIG_MED_R` | `0.01100` | `[0, 8, 7, 5]` | `6/16` | `0/16` / `10` | `14 / 12 / 12 / 8` | `0.000` | FAIL |
| `M7_ROT37_SWAP_LAST` | `0.00780` | `[0, 61, 0, 1]` | `0/16` | `1/16` / `6` | `15 / 16 / 15 / 16` | `1.000` | FAIL |
| `M8_ROT1_SWAP_LAST` | `0.00000` | `[0, 0, 0, 0]` | `0/16` | `1/16` / `6` | `15 / 16 / 16 / 12` | `None` | FAIL |

## Key findings

1. **All three `OMIT_PREV` right-update models (`M3`, `M4`, `M5`) pass the predeclared gate**, with `M4_OMIT_PREV_S37_K63` (wide mixed-case + digits + punctuation alphabet `K=63`, `s=37`, omit-previous-output `slot = p if p < pos(prev) else p + 1`, space trigger `G`) matching the Eyes' flat IC (`0.01148` vs `0.01165`), low short lags (`[0, 7, 6, 8]`), `16/16` exact re-syncs, `11..12/16` full-valid `H5/W1S/H1/H3`, and `N1132` `E4/E5` breakage (`0.000`). Because `pos(prev)` is left-equivariant (`P_B = M o P_A` implies `pos_B(M(c)) == pos_A(c)`), omitting the previous output preserves every shifted isomorph and guarantees `lag 1 == 0` for **any `K <= 82`** and **any stride `s = 0..82`**.
2. **`swap(p, 82) o R_s` (`M7`, `M8`) fails decisively** on local IC, lag spectrum (`[0, 61, 0, 1]` and `[0, 0, 0, 0]`), `E1/W1[37:50)` re-syncs (`1/16`), and `N1132` (`E4/E5` kept = `1.000` on `M7`).
3. **Two-trigger R3 (`M6a`, `M6b`) collapses `E1/W1[37:50)` re-syncs to `0/16`** whenever the second trigger letter occurs inside a differing burst.
4. **Homophonic `M1`/`M2`** fails the `H5`/`H1`/`H3` threshold here (`0..6/16`) because word-position-indexed homophones break when repeated phrases begin mid-word with different word-position parities (though `M1` still produces `lag 2 < lag 3` in `13/16` seeds).

## Next action

Advance **`OMIT_PREV` + right-update deck (`M3`/`M4`/`M5`)** to direct target testing on `data/corpus.json` (both structured/seeded decks up to `K = 64` with zero alignment assumptions, and arbitrary `S_83` decks on Cluster 1).

Reproduce: `uv run --no-project python -B experiments/post_r3_screen/run.py`.
Hashes of corpus, plan, and code are pinned in `result.json`. Generative screen only; no Eyes key fit or family exclusion.

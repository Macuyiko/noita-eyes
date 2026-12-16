# English opening-first beam loses both planted passages

| Plant / trigger | Last depth before certificate | Strictly dominating alternatives there | Loss certified by body depth |
|---|---:|---:|---:|
| 118301 / Mongean | 21 | 565,403 | 22 |
| 118302 / reciprocal after rotation | 9 | 281,772 | 10 |

At the final depth in each row enumeration stopped at **1,000,000 distinct
feasible alternatives**. These depths are upper bounds on when the pooled
beam loses the truth, not measurements of its exact rank. Body depth `d`
means raw E1 `[1:1+d)` (zero-based, header-inclusive). The controls used
continuous passages from the cached English Grimm, not random dictionary
words. The language model was trained on Holmes only (suffix interpolation,
weight 10 at each order, integer millinats, three leading space slots).
The corpus supplied all nine full lengths; only E1 was needed for the
opening gate. No Eyes key fit occurred.

**Certificate.** A proposed opening under a single action fixes which
original slot supplied each observed eye. It is feasible exactly when the
slot-to-eye assignments form a partial bijection; any such assignment
extends to a full starting deck. The search admits only alternatives which,
after first differing from the truth, strictly outscore it at *every*
subsequent prefix. If the true opening survives, so must every one of
these alternatives: its parent survived, its child is feasible, and the
beam cannot retain the true prefix while dropping a strictly better child.
A million such alternatives plus the truth cannot fit. Adding actions to
the pooled search preserves feasibility and leaves the language scores
unchanged, so cannot invalidate this certificate. This avoids materializing
the pooled beam and is not an estimate of its speed.

The lexicographically emitted witness streams were checked for strict
ordering, hashed, and reproduced byte-for-byte after a global relabeling.
A separate physical slot simulator replayed 500 sampled witnesses per run
including all prefix inequalities. The miniature exhaustive pooled blind
beam comparison confirmed all 204 certified losses in 800 comparisons.
Relabeling is an invariance check, not an independent prose sample.

Run `uv run --no-project python -B experiments/prose_opening_beam/run.py`
and `uv run --no-project python -B experiments/prose_opening_beam/check_bound.py`.
The [result](result.json) pins the corpus, prose, key components, code,
language table and witness streams. The trial addresses two English
controls and this exact ranking/order. It neither excludes R3 nor tests
a decoder that scores several panels jointly. The retrospective Eyes and
the W4/E5 reserved heads were not used for selecting or scoring openings.

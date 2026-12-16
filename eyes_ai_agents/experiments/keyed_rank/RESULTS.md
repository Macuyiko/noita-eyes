# Joint unknown-deck search: capability gate failed

**No Noita fit or control search was performed. No cipher/language exclusion
or recovered key follows. The model remains UNKNOWN.**

All eight random-initial-deck planted cases fail the frozen 90% character
recovery threshold, despite the full sixteen one-million-proposal restarts per
fit. The four language objectives pass their constant/unigram sanity checks.
Observed training recovery is 5.7–11.5%; frozen suffix recovery is 3.4–10.9%.
The run correctly stops each mode at the synthetic gate, before target fitting.

Synthetic mechanics tests pass for accepted/rejected Q swaps and F mutations,
including full actual-deck replay, score deltas, membership tables, monograms,
language-window caches and best-key snapshots. Thus a connected/local exact
neighborhood is not itself an adequate unknown-key recovery algorithm.

The independent checker regenerates all synthetic plaintexts, rank groups,
random initial decks, carriers and ciphertexts. It replays every fitted Q/F
pair using actual card lists and recomputes all language scores with scalar
Counters, verifies budgets/selection/gate decisions, and confirms that no real
or control fit is present. It also checks the global-card-renaming symmetry
and endpoint reversal/complement equivalence of each frozen candidate.

Additional diagnostics substitute one TRUE component into the ALREADY FROZEN
candidate, with no refitting or new selection. First-occurrence recovery stays
poor if either component alone is corrected. Repeat positions remain poor with
the candidate F even when Q is corrected; they become exactly correct with true
F regardless of candidate Q, as M01 predicts. Both components were missed, not
just an unidentifiable initial ordering. These are oracle failure diagnostics,
not predictions or evidence about Noita.

```text
uv run --no-project --with numba python -B experiments/keyed_rank/test_engine.py
uv run --no-project --with numba python -B experiments/keyed_rank/run.py
uv run --no-project --with numba python -B experiments/keyed_rank/check.py
```

SHA-256:

- results/keyed_rank.json:
  `2a01cf6c44d52fd56a07c8871155c50961dccbb7820e65dad830c5bf3ee1c72b`
- results/keyed_rank_audit.json:
  `09b93dc1e2bde2bc7f19e9d2c2904eb7e7db1bb3cd21b98d37dd86ebe12948c0`

The arbitrary initial ordering alone costs 413.899 bits before the rank-letter
map and carrier choices. None of this complexity is established for Noita.
Do not increase this run's budget, reinterpret fragments, or turn its failed
gate into a real-data exclusion. A different optimizer would be a new experiment.

## Later post-evaluation full-key objective diagnosis

DIAGNOSTIC_PROTOCOL.md explicitly freezes a no-refit oracle comparison after
the N08 failures were known. The independent scalar scorer verifies that true
planted full keys score better than the selected wrong keys on BOTH splits in
all eight cases: training margins62.6–1031.4nats, suffix margins586.8–1201.1nats.
Thus these failures are consistent with an optimizer limitation; this does
not prove that true keys globally maximize the score or that a new optimizer
will succeed. Kendall order distances1474–1849/3403 are diagnostic only, not
proof that equivalent keys must reproduce the initial order exactly.

```text
uv run --no-project --with numpy python -B experiments/keyed_rank/diagnose.py
```

Separate report results/keyed_rank_diagnostic.json has SHA-256
`13ba98d37730c540e3117af5d05e612d5222945955b42e91111f61c06264cab3`.
The original N08 reports, keys and failed gates are unchanged. This oracle
diagnostic is not a target prediction or Noita mechanism evidence. N14 tests
a separately preregistered macro neighborhood at the SAME original budget.

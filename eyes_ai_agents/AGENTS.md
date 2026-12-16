# Working rules

Read README.md, docs/FACTS.md, and docs/CORRECTIONS.md first. Then inspect
ledger.csv for the proposed family; retrieve old evidence only when relevant.
Do not load the old research log or all historical notes into context.

- The cipher is unsolved here. No mechanism, key, plaintext, or language is established.
- Keep observations, model-conditional deductions, and hypotheses separate.
- data/corpus.json is the sole analysis corpus. Never silently truncate it or
  substitute a benchmark fixture. All positions are zero-based, header-inclusive,
  half-open intervals unless an explicitly converted coordinate system is named.
- A plaintext alignment or crib is a hypothesis, not a ciphertext observation.
- A witness proves compatibility only. Freeze parameters before prediction;
  describe any previous exposure to the evaluation data.
- Controls must preserve the structure that could explain a signal. Apply the
  same fitting/selection budget to controls. Overlapping windows are not
  independent replications.
- UNKNOWN/timeouts are not exclusions. An exclusion must name its exact scope.
- Before a substantial search: state the model, falsifier, budget, controls,
  recovery check, and evaluation split. Add a concise ledger entry afterward.
- Reopen an invalid historical test when justified; do not blanket-ban families.
- Do not rewrite a failure into a success by changing the model after evaluation.
- Record exact input/key hashes and coordinate conventions in experiment results.
- Keep experiments outside the core; avoid importing large old frameworks.
- Run `python -B verify.py` before presenting a new baseline claim.

The old workspace is a read-only reference, not an executable dependency.

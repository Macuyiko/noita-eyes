# Direct exit-support bigram propagation, same five-state cipher

N786's first covered unknown-key source timed out after120s; second is completing.
No target data were fitted under that recovery gate. Do not extend those runs.
New inference question: does an exact redundant local consequence make unknown
key recovery practical? Cipher family, keys, input files, reset,37codes and
universal-no-repeat assumptions are unchanged. No word ties or language.

For each ciphertext c and state t, define Exit[c,t] as the OR of every existing
decoder edge s,c->t. Every observed bigram c,d requires at least one t with
Exit[c,t] AND Available[t,d]. This is entailed by full trace replay. Add it
directly with5existential witnesses per unique directed bigram. No table/path
selection, hints, root-state guesses or extra command identities. Same full
regular decoder model and edge-coloring constructor from pinned N785/N786helpers.

Inputs: exact N786covered_inputs.json, never redraw known keys or coverage walk.
Run source0/source1 then gated actual/control. Each90s/16workers/seed786,
no restarts/hints. This is less time per case than the original120s; no claim
of inference gain unless complete source keys are recovered. Stop after this
new budget, not another unchanged extension. Require both sources recovered
before fitting target/control. Same per-case fitting/selection budget.

Validate necessity directly on both supplied physical keys, every observed
source bigram, and exhaustive195partial no-repeat five-state functions times
30nonempty proper next-symbol domains (5850cases). Independently check every
returned full key, inverse1036cell replay, row/columnregularity, all universal
adjacent input pairs, no hints, logs/status/timings and exact input/code/key hashes.
Sources are constructed mechanical fixtures, not hardness-matched controls;
one frozen N759control is descriptive, no significance test. UNKNOWN excludes
nothing; native UNSAT remains uncertified. A key is compatibility only.

Only data/corpus.json is target corpus, all1036cells; named inputs used solely
as synthetic/control fixtures. Zero-based/header-inclusive/half-open. All data
exposed, no holdout or plaintext prediction. If targetSAT freeze first fullkey,
measure the same two optional input alignments as N786 without changing keys.
Old workspace unused. Preserve N786results as their own experiment.

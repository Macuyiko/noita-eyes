# N68 — joint column-language recovery fails; score alone is not identification

**All four positive recovery gates fail. No Noita pattern, plaintext or key fit
is attempted.** The joint decoder recovers only61–66of1,036characters on the
fresh positives. All eight positive/control searches finish the complete budget.
No English, clock, homophonic variant or cipher family is excluded.

## New recovery question and exact limitation

For an injective shared-position substitution, same-column raw equality is
equivalent to plaintext-letter equality. N68jointly reconstructs nine rows using
that partition, a frozen normalized English Markov model and whole-column
injective assignments. It eliminates q/Kfrom inference rather than searching
them while language remains unknown. This differs from N23/N55/N66; their
failed outcomes are not repaired or relabelled.

This is a **relaxation**, not a complete clock model. With n5/cap2, the streams
`A=[0,1,2], B=[1,2,3]`admit10q, while `A=[0,1,2], B=[1,2,0]`admit none,
yet they have identical column partitions. All120qand direct phase options
are checked for each. A decoded grid cannot therefore authenticate shared q/K.
The implication also fails for random homophonic selection: different raw
symbols may be the same plaintext letter. N33's scope warning remains intact.

## Frozen transductive outcomes

Every worker fits ALL1,036synthetic ciphertext cells. The688/348split below is
only a diagnostic partition, **not held-out or frozen-key prediction**.

| Positive | Source | Full correct /1036 | Prefix /688 | Suffix /348 | Constant prefix/suffix |
|---|---|---:|---:|---:|---|
|0|Exact LM|66|43|23|78 /42|
|1|Exact LM|61|49|12|71 /32|
|2|Frankenstein|62|36|26|101 /42|
|3|Frankenstein|62|34|28|70 /37|

All are below the constant-letter baseline on both partitions, and far below
the933/1,036full-correct gate. The four same-key, panel/split-plaintext-shuffled
controls recover65/47/56/53characters respectively, not positive recoveries.

The two exact-LMpositives are sampled from the SAMEfrozen normalized model
used by inference; the other two use consecutive independent-book passages.
After selection freezes, every selected wrong positive grid nevertheless has
a **higher language score than truth**:

| Positive | True full score | Selected full score |
|---|---:|---:|
|0|-2115.985061|-1898.244109|
|1|-2078.513808|-1888.157467|
|2|-2205.385990|-1943.564775|
|3|-2102.688941|-1837.706618|

These observed comparisons show that this score plus the relaxed constraints
does not identify the planted text. They do not prove a global optimum or
information-theoretic impossibility, nor that every other language/semantic
method would fail. More optimization cannot be assumed to recover truth merely
because the score improves. No truth state, passage index or extra fit is used
as a rescue. No generated fragment is promoted to Noita meaning.

## Algorithm and finite work

- Frozen Holmes first70percent/302,023ASCIIletters, normalized order0/1/2/3
  probabilities with0.1next-letter smoothing. All18,279conditional rows and
  475,254weights are independently reconstructed and checked. First three
  positions use lower-order probabilities, with fresh panel context.
- Each whole-column update assigns up to9classes to distinct letters among26,
  using every affected current/future Markov term and fixed-temperature Gumbel
  edge perturbations. This is heuristic perturb-and-MAP, **not exact Gibbs,
  posterior sampling or a Hastings-corrected chain**.
- Eight restarts/100sweeps/all137columns per dataset;8datasets yield64restarts,
  6,400complete sweeps and876,800native assignment calls. All complete without
  timeout or extra proposals. Of these,394,945column updates change a state;
  unchanged updates are still counted, not silently discarded.
- Only sweep-end states are eligible; first strict best per restart and highest
  recomputed score, ties earliest restart, select the final grid. Initial states
  are recorded but not eligible. All caches are rebuilt before every retained
  sweep score. No first-good/true-key early stopping or outcome-based retuning.
- Exact-LMpositives0/1and Frankenstein offsets200000/210000use new distinct
  q/s/Kkeys. Slots are26distinct positions in0..29, not homophones. Shared phase
  increments30..53guarantee no adjacent raw doubles without altering source
  text. Every8,288physical calibration/control cell replays with its supplied
  mechanical key; those keys are not recovered by the worker.

Controls preserve each panel's prefix/suffix plaintext histograms, use their
positive's same q/s/Kand receive identical fitting budgets, with independent
fit seeds. They do not preserve ciphertext motifs and are not Noita nulls,
independent book sources or a significance test. Resource text was exposed
previously; this is not a new author or historical target holdout.

## Input isolation, preflight and independent audit

Each of the eight fitting processes receives only an NPZcontaining equality
classes numbered by first appearance, lengths, frozen LMweights/offsets/alphabet,
and8start/fit seeds. No raw label identities, ground-truth text, q/s/K,
source offset or positive/control label is passed in those files. The worker
imports the fitter, not the source/truth generator. Exact file schemas, numeric
contents, hashes and seeds are independently checked. This is an audited input
scope, not a formal security proof against every possible side channel.

Before full fits:

-128small fixtures compare compiled versus direct substring block weights,
  cached index changes, full scores and equality validity.
-32tiny assignment problems exhaust all injective assignments.
-16short searches replay complete perturbations, assignments, updates, score
  histories, retention and selection independently. These and the32optimum
  fixtures use818producer-side tiny assignments; verification adds786short
  replay assignments in preflight and786in the final audit, separately from
  the876,800full fitting calls.
-The n5mechanical non-identification example above is checked exhaustively.
-Nine negatives reject equality/inequality violations, wrong LMscore/cache,
  transductive suffix promoted to holdout, plaintext in worker schema, budget
  overrun, relaxation as key and zero-length rows.
-16independent per-column raw renamings preserve the entire equality input.
  They are exact invariances, not sixteen extra independent recovery fits.

The independent checker imports no fitter. It regenerates normalized resources,
every model weight, all plants/keys/shuffles, physical replays and worker files;
rescales nothing after outcomes; verifies all192retained initial/best/final
states by literal full scores and column constraints; reproduces every random
schedule hash, counter, score-history selection and true accuracy/gate outcome.
Both code and six referenced numeric module/source/extension files are bound,
with NumPy2.5.4/SciPy1.18.1/Numba0.68.1and compiler/runtime version metadata.
This is not a complete LLVM/BLASdependency inventory.

The audit passes. It does NOTreplay all876,800full native assignments, prove a
global language optimum, authenticate semantics or supply q/K. Separate
same-agent code is not independent human review. No acquisition/dependency/
execution/audit failure or input replacement occurred in N68.

Bindings:

- Preflight: `b3fc5583310e4db12b47889c38db792a758d597a582239e5f5845e32b6a7af7d`.
- Original result: `e2022b27a2643312c03e9784085cb5d480cca08583a80335bc94369e89f1671b`.
- Completed audit: `2e7090d6d0ddac1b9f6ac59bd1bd3c13c4c7ae79ffa6ee0c62832f3befed7b4c`.

Exact source/code/model/key/plain/raw/worker-input/state/artifact/library hashes
are retained. Eight fit gzip files total183,908bytes, worker inputs2,324,968bytes,
truth fixtures22,045bytes. Timed worker-plus-retained-check loops total38.980879
seconds, including subprocess compilation/checks rather than isolated kernels.
Original producer bytes retain audit-pending status; separate audit supplies
verification. Writers refuse overwrite; no commit/push or external acquisition.

```text
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 --with numba==0.68.1 python -B experiments/column_language/run.py --preflight
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 --with numba==0.68.1 python -B experiments/column_language/run.py
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/column_language/check.py
uv run --no-project python -B verify.py
```

The sole analysis corpus remains `data/corpus.json`, full1,036cells/SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, loaded for
integrity/shape only. **Zero target partitions, letter fits or mechanical-key
fits**. Positions zero-based/header-inclusive/half-open. All historical target
data already exposed. No Noita plaintext or predictive claim is made.

After the reviewed ledger-only manifest update, baseline verification passes
14tests,24hash-pinned files and82scoped ledger entries. It is not a decryption.

## Complete solving-objective audit

Actual mechanism/key: **not recovered**. Meaningful full nine-panel plaintext:
**not established**. Independent distinguishing solution validation: **not
achieved**. The full goal stays active. This failed relaxation does not close it
or create an overall blocker; all earlier failures/UNKNOWNs remain unchanged.

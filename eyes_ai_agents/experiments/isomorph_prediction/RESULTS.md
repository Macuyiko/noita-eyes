# N20 — local W1 isomorph confirmed; claimed independent prediction invalid

**No cipher, key or plaintext recovered. The historical composition test cannot
validate a repeated-plaintext interpretation: its result is mathematically
entailed by its premises. W1 does contain the reported local length-33
isomorph, but not the tested global 30-shift equality-structure rule.**

## What survives the source audit

The old read-only `petri/ISOMORPH_LATTICE_RESULT_20261017.md` describes W1 as
30-periodic, and claims that composing two isomorphs predicts another match
which chance relations would not satisfy. Its code and underlying result use
full, header-inclusive coordinates. Reviewed source hashes and exact scope are
recorded in `sources.json`; none of the old code was imported or executed.

Recomputation from **only** `data/corpus.json` confirms:

```text
W1[33:66] <-> W1[63:96]     length33, equality-pattern isomorphic
```

The right extension fails at the very next cell. A direct source certificate is:

```text
W1[57]=28  -> W1[87]=10
W1[66]=33  -> W1[96]=10
```

A bijection cannot send both 28 and 33 to 10. Thus the fixed-start maximal
isomorph has length 33, not a silently extended whole-message relation.
This does not dismiss the actual local pattern match as a coincidence.

## Why the composite is not an independent prediction

For each of the three positions i=0,1,2, the original length-33 relation already
contains **both** edges in this path:

```text
W1[33+i] -> W1[63+i] -> W1[93+i]
```

The first edge is generator offset i; the second is offset 30+i. The shared
middle interval is W1[63:66]. The resulting composite is only:

```text
W1[33:36] <-> W1[93:96]     length3
```

Equality-pattern isomorphisms are partial bijections. Restrict both to the same
middle interval and compose: their outer words MUST be isomorphic. This holds
whether the original matches came from repeated plaintext, a cipher template,
random data conditioned on those matches, or something else. There are **zero
independent composite tests** here. No causal relation, recovered input word,
or new plaintext equality follows.

This logical problem applies to the historical test's general composition
rule, not just W1. A test could become informative by predicting previously
unconstrained positions or a separately frozen map outside the overlap; the
old restricted-composite check did neither. This does not invalidate proper
key-specific composition predictions with genuinely new constraints.

## Exact global claim tested—and its limits

The fixed stronger hypothesis was one bijection sigma satisfying

```text
W1[i+30] = sigma(W1[i]) for every i in [1:73]
```

It already fails in the first 30 training pairs:

```text
W1[1] =66 -> W1[31]=19
W1[12]=66 -> W1[42]=48
```

The same input 66 cannot have both outputs. No consistent prefix map is
available to freeze; **no held-out map forecast is claimed**. The three
complete body blocks W1[1:31], [31:61], [61:91] also have different equality
patterns. Do not shift the origin or choose another period after this result.

This rejects only the named global equality-structure rule. It does **not**
exclude a periodic cipher with arbitrary varying plaintext, a progressive
cipher, other windows, or the true local length-33 isomorph. A periodic cipher
alone would not require the unknown plaintext to repeat every 30 characters.
The narrower statement “one local W1 pair is isomorphic at shift30” remains true.

## Capability, controls and independent audit

- All 2,916 triples of length-4 words constructed from 81 three-label middle
  words and 6x6 permutations satisfy both premises and the composite. A broken
  composite negative also fails one premise, exactly as the theorem requires.
- All 512 subsets of the nine possible three-label pair constraints agree
  with exhaustive enumeration of the six possible permutation completions.
- Sixteen complete synthetic 83-label maps are recovered from training pairs
  and predict 1,328/1,328 second-application pairs. All 16 deliberately corrupted
  evaluation cases have an explicit source-pair contradiction.
- Sixteen global corpus renamings preserve all local/global conclusions and
  conflict offsets. These are invariance checks, not significance nulls.
- The independent checker imports no runner, uses pairwise equality comparisons,
  reconstructs real conflict witnesses directly from the canonical corpus,
  verifies that both edges of each composite path were already generator
  constraints, and regenerates every capability/control case. All checks pass.

All 1,036 canonical symbols are loaded unchanged; this audit's target is W1.
Coordinates are zero-based, header-inclusive, half-open. No plaintext/alphabet
map is fitted, `key=null`, no search budget is expanded and no model is repaired
after evaluation. Target and historical claims were previously exposed.

## Reproduce

```text
uv run --no-project python -B experiments/isomorph_prediction/run.py
uv run --no-project python -B experiments/isomorph_prediction/check.py
uv run --no-project python -B verify.py
```

- Results SHA-256:
  `6f42943515364b9fb0d19a7c282357e4c00b19d3ffdcc89f9972ea893512beb6`.
- Independent audit SHA-256:
  `3cd6c2396935e8168bce22f08ef3ce62c75459c72f2c4b8d646a944a2324a5ff`.

The result removes an invalid rationale for pursuing a 30-clock recovery model;
it is not a solution or an overall research blocker. The full mechanism/key,
meaningful full-corpus decoding and independently distinguishing evidence remain
unrecovered. Baseline verification and these logical checks cannot replace them.

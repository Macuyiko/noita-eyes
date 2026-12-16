# Short periodic substitution schedules: conditional passage consistency

**No key, text, language or mechanism was recovered.** A larger input alphabet
does not fix the contradictions below: they violate injectivity within a phase.

Model: a fixed substitution per position modulo d, the same phase origin in all
panels, one ciphertext symbol per input character, d=1..16. No input alphabet
cap or language is imposed. The premise that each supplied isomorph represents
equal plaintext is a **hypothesis**, not a ciphertext observation.

| Equal-plaintext premises | Periods passing the necessary partial-decoder gate |
|---|---|
| Three primary windows H1, H2, H3 | 10, 14, 15, 16 |
| Those three plus overlapping H4 and W1 shift30 | 14 |

Every other tested period has a source-backed collision path saved in
`result.json`. These paths equate two distinct ciphertext symbols under the
same phase's decoder. They are impossibility certificates for the **model plus
named equal-word premises**, irrespective of alphabet size. They do not exclude
periodic ciphers with different plaintext, panel phases, or untested periods.
Header-inclusive coordinates are used; dropping one common header shifts all
phases together and leaves the conclusion invariant.

## A two-equation obstruction for an alternating alphabet

H2 hypothesizes E4[75] and E5[76] have the same input character. H3 hypothesizes
E4[75] and W4[78] have the same input character. Therefore E5[76] and W4[78]
must have the same input character. Positions 76 and 78 have the same phase
modulo 2, but their actual ciphertext symbols are **42 and 53**. A fixed
injective substitution at that phase cannot emit both for one character.

This is not a 26-letter argument. Digits, punctuation, accents, or a much larger
alphabet cannot repair this particular collision. Abandoning an equal-word
premise or the shared phase/reset assumptions can change the question.

## What the period-14 pass means

It only means the declared equations contain no within-phase decoder collision.
The saved witness has 88 equality components for the five-window set; assigning
each its own input label constructs a partial decoder on an unrestricted
alphabet. Those labels are not letters, and 88 is **not a lower bound** on the
true alphabet: components can potentially share labels across phases. This
does not establish a complete key with exactly 83 cipher symbols. An unrestricted
extension may need unobserved cipher symbols; that is not an identified Noita
encoding. No text or full-corpus explanation has been produced.

Only the frozen range 1..16 was tested. Its single necessary-gate survivor is
not evidence for historical period 14, a significance result, or an invitation
to tune the period range or fit language keys after evaluation.

## Verification and limits

All 1036 symbols come from `data/corpus.json`; the raw zero-based,
header-inclusive, half-open windows are stored exactly in the result. All
passages were previously exposed. There is no unseen test set or prediction.
The extra windows are overlapping consistency constraints, not independent
replications. No score or statistical null comparison is made.

Eighteen full-shaped planted texts use periods 2,3,5,7,11,16 and input alphabet
sizes 37,63,83. Their declared true periods pass; every plant receives the same
16-period/two-equation-set budget. These are compatibility recovery checks,
not unique key recovery. Global ciphertext relabeling preserves all outcomes.

The runner's pre-target toy tested union-find logic against 64 exhaustive tiny
oracles. The independent audit additionally calls the actual production gate
on all 64 toy edge graphs; this direct gate check was added **after target
exposure**, without changes to the model, runner, equations or recorded result.
Its actual/planted result audit instead uses an independent graph traversal,
checks every saved contradiction against the source, and verifies all positive
component partitions and planted keys. The receipt binds current code, plan,
corpus and result hashes and gives exact planted input/key/ciphertext hashes.

```text
uv.exe run --no-project python -X utf8 -B experiments/periodic_passage_consistency/check.py
```

This gate weakens a simple shared short-schedule interpretation of the repeated
passages. It supplies no positive construction clue. Stop here rather than
turning a partial period-14 witness into another unconstrained key search.

# A compact derangement encoder does not fit

The candidate was motivated by two observations together:83 observed numeric
states and no adjacent equal states. Cubing permutes the83 field elements,
and exactly28 shifts k make either z'=z^3+k or z'=(z+k)^3 fixed-point-free.
Thus a28-symbol alphabet can drive a tiny invertible encoder which guarantees
both properties. This was an explanatory construction hypothesis, not a claim
that the Eyes use it.

## Actual result

All6806 affine numerical state encodings z=a*raw+b were checked for each rule.
Every key violates the proposed28-shift alphabet on the training transitions.
Moreover, every candidate requires at least81 distinct decoded selectors in
those passages. Thus even allowing an arbitrary28-selector alphabet, rather
than the specific no-repeat set, cannot fit this family.

This is an exact finite exclusion of the two declared rules under affine state
encodings. It is not an exclusion of other nonlinear state encodings, other
permutations, larger selector alphabets, general permutation ciphers, or a
different construction of83 symbols. No additional exponents, exceptions,
panel-specific keys, language model, or plaintext crib were introduced.

All1036 target values were loaded. Necessary transitions were tested strictly
inside full[1:n], so no assumption about the first cell or initial state was
needed. Training current positions are full[2:floor(2*n/3)),670 transitions;
reserved current positions are full[floor(2*n/3):n),348 transitions. Because
no target key survives training, target reserve evaluation is empty. Corpus
coordinates are zero-based/header-inclusive/half-open. All target data were
previously exposed; this is retrospective, not blind discovery.

## Recovery and independent check

Two fresh shape-matched plants, one per rule, recover precisely the supplied
affine key and its unavoidable sign equivalent. Each supplied key predicts
all348 reserved selectors exactly. Every83-state/28-shift operation is
invertible and fixed-point-free. Two deliberately corrupted transitions reject
the supplied keys. These are structural encoder checks, not recovery of text.

A global affine relabeling of the actual raw values preserves all repeats,
literal copies, counts up to renaming, and panel lengths. The same full search
gives exactly transported failures and identical support histograms. This is
gauge invariance, not an independent random null, p-value, or evidence for the
cipher. The independent checker repeats all54448 candidate evaluations across
the two plants, actual and control, using an expanded cubic polynomial and a
separately constructed inverse table. It verifies every first-failure source
position, full training support histogram, frozen key, reserved plant selector,
damage case, and source/plan/code/result hash binding.

The attractive qualitative explanation fails the actual data. Park these two
concrete rules. No plaintext, historical key, mechanism, or language recovered.

Receipts: result.json, audit.json, plants.json. Reproduce with
`uv.exe run --no-project python -B experiments/cubic_encoder/run.py` and
`uv.exe run --no-project python -B experiments/cubic_encoder/check.py`.
Registration's first baseline check rejected a nonpermitted ledger status label
EXCLUDED_SCOPED. Only the new row's label was corrected to OBSERVED; the exact
exclusion scope and all older rows were unchanged. The initial row is preserved
in registration_initial_row.csv. This was a bookkeeping error, not a failed
experiment or a change to the result.

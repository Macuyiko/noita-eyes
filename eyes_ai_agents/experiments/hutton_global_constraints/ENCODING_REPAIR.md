# Before any recovery fit: finite initial array

The initial preflight enumerated all32 tiny cases without a disagreement but
failed its fixed-key n83 check: native UNKNOWN/timeout5000ms. Diagnostic
fixed_initial_failure.json records6816 quantifier instantiations. The initial
identity array was a Lambda over all integers. Original worker and preflight
are retained as worker.lambda_initial.py / preflight.fixed_initial.py.

Before ANY unknown-key recovery or actual fit, replace only initial array
representation with83 explicit Select(A0,c)=c constraints, c0..82. Every array
query indexes observed c or plaintext p in0..82, so values outside the carrier
are irrelevant. This removes the quantified identity without changing the
finite cipher relation. Repeat the entire mechanical preflight; initial failed
gate is not rewritten as a pass. No changed model, source, password, numerical
solver parameter, recovery timeout or target selection.

The finite-only version also times out on the same fixed-key fixture within
5000ms (fixed_finite_failure.json; worker.finite_initial.py retained). Before
any recovery fit, add a redundant dual array D[position]=card, initialized
identity and updated by the same swaps. Assert p=D[j] and c=D[i] alongside
j=A[p] and i=A[c]. This changes propagation, not finite cipher semantics:
the two arrays remain inverses by induction from the same initial identity.
All32 exhaustive tiny equivalence tests and the fixed83 fixture are rerun
with this representation. Original two failed runtime checks remain failed.

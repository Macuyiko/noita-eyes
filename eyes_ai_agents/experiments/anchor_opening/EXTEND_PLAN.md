# Longer two-anchor prefix gate

Apply the unchanged exact solver to the two-anchor `{0,1}` motif with common
reset before raw 1, following the original successful 26-cell gate. This is
the narrower anchor set and the faster of its two original framing controls.
Freeze widths and evaluate body-prefix depths 42 and then 64 in every panel,
with 45 and 75 seconds respectively per solve, 16 workers, and the original
solver seed. Use one newly generated planted control with the same prefix
branching as the target at both depths. Run each target only if its same-depth
plant yields a valid key. Stop at the first cap or infeasibility in that
series. Track presolve separately from search. All target data were previously
exposed. Any saved key is a prefix compatibility witness, with separate
frozen continuation replay on the remaining corpus.

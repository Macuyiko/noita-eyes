# Explain the chart-free source exclusions

Check the four shared-codebook infeasibilities with an independent SAT
model using equal-code Boolean variables for pairs of occurrences of the
same character. Add transitivity, existential endpoint-repeat obligations,
and marked local pattern choices. Omit the code-count cap and the component
lower bound. Test each fitted control, then each of the four rejected source
placements. If the model is unsatisfiable, use guarded constraints to
extract a core, delete constraints until each remaining one is necessary,
and retain a witness assignment for each one-constraint deletion. Cap
each call at 30,000 conflicts. No SAT result supplies a chart or plaintext.

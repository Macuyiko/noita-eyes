# Lag-two diagnostic after shared openings

The initial uniform-input calculation used whole panels. Repeat it after
dropping each panel's complete raw-1 common prefix with any other panel,
regardless of the hypothesized header framing. Also drop one additional
cell to keep the constrained branch edge out of the test. This makes the
Bernoulli calculation conditional on independent uniform inputs in private
tails, so duplicated prefixes cannot contribute independent trials. Keep
the same three raw phase classes and Bonferroni factor. Retain the initial
test as exploratory. The cut depends on literal opening structure, the
input distribution remains a diagnostic, and all data are exposed.

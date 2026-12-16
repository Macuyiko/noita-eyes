# Cover every startup length for the three rules bounded by two

Select only the rule recipes for which both completed local bounds
are at most two. Under the two whole rank-word equalities, all true
startup disagreements for these rules fit the two-cell allowance.
The same native prune now ignores the first two slot-map entries
per passage and checks every input rank exactly as before.

Generate one isomorphic arbitrary-deck control with a two-cell
startup mismatch in at least one passage, through the same lengths
and native thresholds as before. Test it in both the one-cell and
two-cell modes. Require a replayable positive of the two-cell mode
before the three Eyes rules are run. Cap each native solve at 65
seconds and 250 million nodes, in a bounded container. A negative
is conditional on the rank equalities and exact rule recipe but
covers all startup lengths. A cap remains unresolved.

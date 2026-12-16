# Two-eye blocks remain possible and no particular pair is forced

Every even orbit size from 68 through 82 is compatible with the main
entry-trimmed map hypotheses and a partition into pairs. Every even
size from 74 through 82 is also compatible after adding the full,
gap-independent Caboose hypotheses. These are 13 exact feasibility
results, independently obtained by CP-SAT and direct-pair Glucose4.
They concern the common visible relative action, not a full cipher.

For each dimension a second compatible pairing shares no pair with the
first. Consequently no individual mate relationship is required by
these map constraints at that dimension. Moreover, both pairings admit
completed permutations whose generated action is transitive on all n
included eyes. Thus relaxing orbit transitivity did not create the
compatibility result. All 26 completions are explicit and replayed.

This clarifies N610: its four-block and six-block lower bounds do not
rule out many small packets. The observed partial maps allow arbitrary
hidden pairings to vary extensively. The result supplies no evidence
that the author's mechanism uses such pairs, and it does not establish
an underconstraint result for every GAK/XGAK formulation or equality policy.

## Exact matching formulation

Each unordered pair means that its eyes share a two-element block.
Whenever a partial map sees both members, that pair and its image pair
must have equal truth values. Union-find compresses these equalities.
If a compressed class contains two different pairs incident to one eye,
the class cannot be true. Every remaining class is a bundle of disjoint
edges. Choosing bundles with exact matching coverage and map-preserved
inclusion is sufficient and necessary for the specified pair partition
problem. All eyes in the large map component must be included; other
eyes can be inside or outside. The independent SAT implementation uses
uncompressed pair variables and direct equalities, with no named blocks.

Both methods passed three fresh, randomly relabeled 80-eye forty-pair
plants under the same ten-second budget used for actual models. They
recover compatible partitions, which need not be generating partitions.
Both agree with exhaustive matching enumeration on 32 tiny fixtures.
All 13 actual models completed in under a second per implementation.
There are no timeouts in this specialized experiment. The earlier failed
general block gates remain unchanged and are not recast as successes.

## Scope and audit

The disjoint alternatives are obtained by prohibiting every pair in
the first CP witness at once. SAT plus independent replay certifies
absence of a forced individual pair. This is not an estimate of the
number of solutions, entropy, probability or statistical significance.

Completion fixes every observed map edge, extends the induced partial
block permutation, and fills the within-block injections. Fixed-seed
random completions are tried up to 256 times. The first jointly
transitive completion is retained; no key prediction or uniqueness is
claimed. Its induced permutations need not be input updates of a
consistent cipher: connecting these relative actions to complete panel
histories remains an additional problem.

The standard-library match_audit.py independently reconstructs maps from
raw corpus coordinates, re-enumerates the 32 tiny matching oracles,
checks plant and actual partitions, checks disjointness, and checks all
83-point permutation completions, raw edges, block preservation and
orbit reachability. matching.json, alternatives.json and match_audit.json
store exact hashes and witnesses. A syntax error in the initial
alternatives.py launch was fixed before any calculation in that script;
no model or budget changed.

All 1036 symbols are loaded from the sole corpus, all previously exposed.
Coordinates are zero-based, header-inclusive, half-open for intervals.
Primary windows omit their first cell; Caboose uses the gap-independent
subruns recorded in the receipts. No old overlapping policy, language
assumption, input-alphabet cap, crib or plaintext is imported. The shared
repeated-input interpretation and globally consistent visible action are
model hypotheses. A compatible group action is not a decryption.

Commands: matching.py and alternatives.py with uv, ortools and python-sat;
match_audit.py with the standard-library uv Python runtime. Full baseline
verification is separate from this experiment's witness audit.

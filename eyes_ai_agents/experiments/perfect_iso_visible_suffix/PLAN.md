# Hidden-state multiplicity above identical visible suffixes

Use the N604 finite reversible perfect-isomorphism guarantee
on a common reachable orbit. On the minimal predictive
quotient the left action is free, and it relabels every
word's emitted symbols by one label permutation. Thus
distinct left actions that fix all labels of an actually
emitted suffix produce distinct complete predictive states
sharing that suffix. Different images of one probe label
certify different actions.

Reconstruct partial relabelings from three fixed policy
families: H3 plus H5, the three main windows, and the three
plus the E1/W1 stutter, each with both the full and
one-cell-trimmed entry convention. Use raw windows from
N604 and N801. These are input-alignment hypotheses.
Do not require a common reset, an alphabet cap, a readhead
rule or reverse-input decoding. All analyzed suffix cells
are raw index 3 or later.

For every actual contiguous suffix of lengths 1 through 8,
search the partial tuple graph for distinct images of a probe
label under words that fix every suffix label. Use both
directions of every partial map and deduplicate equal sets
of suffix labels. Retain the strongest certificates for each
length and policy, including actual coordinates and exact
generator paths. Bound search by 20,000 tuple/probe vertices
per suffix and 30 wall seconds per policy. A missed witness
or capped search gives no upper bound on required memory.
For each length refine the best single-probe certificate
with a second probe, while fixing the first point. The
product of the two orbit lower bounds is a stabilizer
lower bound. Retain both path certificates.

Positive control: full four-card symmetric relabelings of
a deck, whose repeated visible head leaves six possible states.
Boundary control: 83-label one-register translations, whose
point stabilizers are trivial. Independently verify reachable
suffix counts and every reported raw path. Record exact input
and artifact hashes. All corpus values and windows are exposed,
and all positions are zero-based, header-inclusive, half-open.

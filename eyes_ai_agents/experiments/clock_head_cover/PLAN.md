# Whole-corpus support bound for the shared fixed clock

Use one 83-cycle, one arbitrary starting chart shared across
panels, and an arbitrary set of usable read heads. No equal
plaintext alignments or alphabet names are supplied. For
label c, every occurrence at time t needs head q[c]-t mod 83.
Use all nine full panels after each explicit reset origin.
The first cell is included for raw 0 and omitted for raw 1.

First select the five labels with the most distinct occurrence
residues, ties by ascending label. Exhaust their relative
rotations with different ranks, fixing the first rank to zero.
Independently check their minimum union. Then condition the
full-cover search on these five densest patterns, trying
caps equal to their minimum and one and two positions above.
When at most one new head may be used, enumerate that extra
head and check exact rank matching. Otherwise branch on feasible
unused ranks and test future labels. Limit each full role query
to 350 million placement tests or 65 seconds. Capped queries
remain open. Exact support bounds of prior N166/N167 are
unchanged. All labels and cells were previously exposed.

Check the subset minima and full search against all permutations
on tiny fixtures. Fit two 83-card physical plants with shared
arbitrary decks and noncontiguous read heads generated with
26 and 41 available heads. Use the same search rules, and
replay complete physical witnesses. No statistical claim.

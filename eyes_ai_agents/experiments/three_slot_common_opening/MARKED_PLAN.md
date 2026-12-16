# Project the full three-panel body onto one and two marked cards

Keep the frozen chart and common reset at raw 1. Ignore the identities
of unmarked cards. Track each marked label at every read, including its
forbidden emission when some other label is observed. Require a joint
position immediately before raw 25 that is reachable through the 24-cell
opening and viable through all three entire suffixes. These are exact
necessary projections for a physical replay. Allow unmarked identities
to vary between tests and apply no H1 ties.

Compute each label's cut domain. Then take the 24 label pairs with the
smallest product of single-card domain sizes, lexicographically breaking
ties. Track the two cards under the same legal move at every read; each
pair retains distinct positions. Require one simultaneous assignment
of all label positions at the cut, checking all-different and the 24
pair tables with 16 CP-SAT workers and a 12-second limit. Only an
empty domain or proved-infeasible projection excludes the full model.
Use the same procedure and pair selection on the full matched plant;
its true cut deck must survive every projection. Check the transition
graph against literal exhaustive miniature deck traces. All target
codes come from data/corpus.json and were already exposed.

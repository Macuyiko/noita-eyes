# The local bound is entailed, not a new cipher assumption

In N179/N180 each panel has exactly one selected header rank r. For every
residue z the existing clauses then force B[m,z] iff U[(z-r)mod83]. The map
z->z-r is bijective. Summing Boolean values gives sum_z B[m,z]=sum_s U[s].
Consequently the existing bound sum U<=37 implies sum B[m,*]<=37 separately
for every panel, independent of q, source text or observed data.

For a model satisfying the old formula, set each new sequential-counter bit to
the threshold truth of the corresponding prefix sum of B. This extends it to
a model of the strengthened formula. Conversely, discarding the new counter
variables/clauses from a strengthened model leaves all old constraints intact.
Therefore both formulas have exactly the same feasible q/U pairs. Auxiliary
variable identities change no cryptographic parameters or cipher/key cost.

The counter implementation is copied from the same tested own sequential
counter. Existing Q/U/B variables and their counter variables retain their old
IDs; added local auxiliary IDs come afterward. copy_map.json binds every exact
source/replacement/result hash. The independent checker repeats the schema
construction with its own counter implementation, verifies96 tiny classification
oracles/new hashes, and supplied-key clause satisfaction at actual lengths.

At n83,cap37 each added83-input counter has3034 variables/6077 clauses. Nine
panels add27306variables/54693clauses:51671variables/281966clauses total.
This is a statement about the679-body-prefix shape, not an actual fitted key.

The propagation effect is a hypothesis about solver behavior. A logically
redundant bound can help unit propagation, but it can also add overhead or
change branching adversely. Fresh keys and changed formulas do not isolate a
causal speedup versus N180. N181 has its own fixed capability gate and cannot
retroactively pass N180, prove why it failed, or exclude the underlying model.

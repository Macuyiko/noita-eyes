# N71 — exact regular-transition completion prerequisite for mixed autokey

## Scope and reason, before new corpus statistics

N24/N66's deterministic-increment hypothesis is
q(c_m[t])=q(previous_raw)+s(letter) mod83, shared bijective q, distinct nonzero
increments, previous raw0 at every panel reset, ordinary first symbols.
No language/plaintext/key/mechanism is established. Failed N24/N66 recovery
and N70's unrelated shared-POSITION-clock calibration remain unchanged.

Before another key search, test a weaker EXACT prerequisite. For Ldistinct
nonzero increments, the union of all state transitions is a simple loopless
directed L-regular graph: each increment is a permutation with no fixed point,
and different increments have different images/preimages at every raw state.
The observed prefix edges must embed in that graph. Conversely any loopless
L-regular digraph decomposes into Ledge-disjoint derangement permutations by
bipartite perfect-match extraction. It need NOTbe a conjugated cyclic graph:
its permutations need not commute or have83cycles. A witness is only completion
in this broader noncommuting relaxation, NOTa compatible additiveq/s/key/text.

Frozen caps26/27/30 reflect the prior26letter,27space and30cap hypotheses; no
post-outcome cap/reset/header changes. A smaller r-regular completion can be
padded to L<=82using a perfect matching in the regular off-diagonal complement;
therefore an Lcompletion rejection excludes AT MOST Lunder the stated model.
This is about raw=current-state deterministic updates, not arbitrary hidden
deck state, a free synchronous clock, noninjective emissions or time dependence.

## Exact decision and certificates

All83raw labels are variables, whether observed or not. Build distinct directed
edges from each panel's firstfloor(2len/3)prefix: previous0->first, then adjacent
raws, no panel joins. Record each edge's FIRST(panel,position,predecessor)source.
Observation scope688cells, fullcanonical1036loaded unchanged,348suffixunused.
Alltargetdatawerepreviouslyexposed; no historical heldout/prediction claim.

For each cap independently, reject an observed self-loop or in/outdegree>Lwith
literal source witnesses. Otherwise row deficits r_u=L-outdeg(u), column
deficits c_v=L-indeg(v). One finite integral maxflow network:source->leftu with
r_u, absent off-diagonal u->v unitcapacity, rightv->sink withc_v. Requiredflow
R=83L-|E|. Dinic FIFOlevel BFS, ascendingadjacency insertion, DFSblockingflow,
no native solver/time/conflict/iteration cap. If maximum<R, save reachable
left/right sets as a cut with capacity<R; this is a complete exact exclusion.
If full, save all added edges and extract Lperfect matchings by ascending-left/
ascending-right augmenting DFS, removing each matching. Save every permutation.
They prove the RELAXATION ONLY. Never splice independent cap witnesses into q.

Independent checker reconstructs source edges and computes degree/loop bounds,
literal cut capacity or full regular graph/permutations, all83row/column counts,
off-diagonal uniqueness/observedcoverage, hashes/model/reset/cap and coverage.
It imports no producer and needs no faith in the maxflow's negative search:
cutcapacity<R itself suffices. Tiny exhaustive oracles verify completeness.
Falsifier:any knownmodelpositive excluded, invalidcut/permutation/scope/hash/
source/coverage/count=>INVALID_TEST, never a cipher exclusion. UNKNOWNnotexcluded.

## Frozen budget, controls, recovery/soundness check and split

Preflight exhaust ALL64loopless n3digraphs at caps1/2 and ALL4096loopless n4
digraphs at caps1/2/3 (12416graph-cap cases). Independent oracle enumerates every
off-diagonal regular supergraph mask and tests containment; compare everydecision
and source-independent cut/witness. No timeout/coverage replacement.
Eight real artifact mutations reject bad source/degree/cut, duplicate permutation,
fixedpoint, missing edge, wrong cap/reset scope and UNKNOWN-as-exclusion.
These are proof/compatibility capability checks, NOTplaintext/key recovery.

Seed(role,i)=first4SHA256bytes big-endian of N71|2026102971|role|i masked31bits.
32fresh SUPPLIEDKEY83label positives:Random(seed('positive',i))draw q=sample83,
26distinct increments sample(1..82,26), then9rows of uniform choices0..25 at
canonical lengths, encrypt resetting previousraw0. No language source or retry.
Each known fullphysicalkey replays1036cells, each observed prefixedge belongs
to its known26regulargraph, and caps26/27/30must allsurvive. Unobserved labels
retained, no fullkey recovery gate.16globalrenamings fixing raw0ofpositive0
transport known graph and suppliedq and check observed/completed invariance
ONLY, not extra fits/recoveries. Pad known26graph by smallest unused nonzero
increments for27/30soundness checks, no fitted phase/key.

Actual+16UNCHANGEDN44controls use the same three exactcaptests, full budgets,
degree/flow/decomposition rules. Controls regenerated ONLYfrom frozenN44raw
control algorithm using results/conditional_gap.json mask and originalN44index
hash; labeled panel/split histograms, knowncontexts/copies and no doubles held.
These controls are NOTnewindependent ciphertexts, and sharedcontext cases are
dependent. No pvalue/rank or clock-support evidence from surviving controls.

Maximum(32positive+1actual+16control)*3=147fullsize systems. Early degree/loop
reject skips maxflow; all other cases onecompleteflow+ifSATLmatchingextracts.
No alternative inputs,cap,root/reset or solverbudget. Prefixonlyconstraints,
no suffix statistic/model/letter/source fit. Data/corpus.json solecanonical
analysiscorpus SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
coordinateszero-based/header-inclusive/half-open. Rawtransitionedgesincorporate
reset0byHYPOTHESIS; sourceobservationsseparatefromthatpremise.

Separate same-agent proofcheck, not humanreplication or historicalauthentication.
Standardlibraryonly/outsidecore, nooldworkspaceexecution/delegation/HTTP/OSchange.
Writersrefuseoverwrite; exactinput/key/code/hashes+outcomes+limitations inresults,
ledger/reviewedmanifest thenpython-Bverify.py. Fullmechanism/key, meaningfulall9
plaintext and distinguishingvalidation remain the actualgoal; this prerequisite
can only prune a scope or document a surviving relaxation, not solve the puzzle.

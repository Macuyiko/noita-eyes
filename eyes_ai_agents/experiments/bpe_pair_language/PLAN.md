# N383 — full canonical BPE language as pair constraints, then fresh recovery

Frozen before new graph computations or fits. N382 was progress: one83-token
natural BPE recovery339/348, second0/348; gate failed, actual/control unrun.
Its optimizer used only56direct forbidden parent pairs. Revisit with a stronger
exact grammar constraint, not added starts/temperatures or dictionary retuning.

Claim to verify for OUR ordered-pass BPE semantics (fresh IDs, left-to-right
nonoverlap perrule): reachable final token sequences form a2-local language
when every learned token is reachable alone. Start base alphabet complete
pair graph. On merge u,v->z, expand z back to uv at the preceding stage. Pull
back old adjacency: old edges unchanged; G(p,z)=Gold(p,u), G(z,q)=Gold(v,q),
G(z,z)=Gold(v,u). Internal uv must be legal. Then forbid(u,v); ifu==v also
forbid(u,z), since odd leftover u must come after all zz... in its run. All
tokens remain reachable alone. This inductively characterizes EXACT canonical
output streams, not just a subset, if the single-pass lemma is sound.

Mechanics before any new fits: exhaustive all reachable grammars from2base
symbols with0..2merges, and all output strings length0..4;32fresh reachable
grammars with3..5merges and256fixed random output strings length0..7each. Compare
graph language with literal expand+ordered re-encode, not graph-based oracle.
Include self-merge aa->z negative pair(a,z) as a required catch that raw parent
forbiddances miss. For frozen N382grammar compare ALL6889pair encodings directly,
and graph/canonicality of ALL448 retained N382prefix maps. Those exposed maps
are verification, not predictions or added candidate selection. If ANY mismatch,
stop inference as INVALID/UNKNOWN, preserve mismatch; no model repair/sweep.

Only if all mechanics pass: use SAME N382natural grammar, source normalization,
tokenLM, penalty20, native swapkernel and8starts250k/T15->.5 algorithm. Replace
the partial forbidden mask by complement of the proven FULLcanonical graph.
Every fully canonical key retains unchanged token-LMscore. Source/grammar not
retuned; input source provenance and its limitations unchanged.83vocab27base
English/space is still one conditional candidate, NOT historic language fact.
Keep exact full re-tokenization verification and frozen prefix selection.

Fresh plants are N382generator indices2/3 (seeds382003/4), hence held-out final20%
TOKENoffsets18000/22000; no coverage/no-double conditioning or resampling.
Fit seeds383100/383110. Both>=314/348 reserve IDs AND entire body canonicality
admit actual383500/control383600. Failed gate leaves target/control UNRUN.
Max4fits32starts8m attempts, same600s between-start guard UNKNOWN. No extra
cleanups, restarts, graph changes or token/header/language/penalty variants.
Model raw[0] external, shared raw83-token bijection; full1036 retained,1027body,
train679reserve348; raw0based/headerinclusive/halfopen, expanded offsets separate.
All target/resource exposed; same-author held-out prose, not blind historical
holdout, not joint unknown-grammar inference. True-key scores postselection only.

Before fits32native/scalar objectives and16swap deltas with NEWmask. Retain all
N382init/best/final/checkpoint maps and forward checks, freeze before reserve.
Same N370control preserves raw/phase split counts/bigrams/endpoints/repeated4grams;
different training3grams required. One comparator not pvalue. No two-row work.

Independent checker imports no optimizer: independent pair-language recurrence,
literal re-encoding/all toy/6889pair/448exposedmap comparisons, exact frozen
N382table/source hashes and all new scorefixtures/sourcekey-carrier-RNG/full
retainedmap scores-canonicality-selection-freeze-output-metrics-gates. Not all
stochastic trajectories or global optimum. Ledger+onlyledgerSHA+verify.py.

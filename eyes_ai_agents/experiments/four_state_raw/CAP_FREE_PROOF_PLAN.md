# Proof of the capacity-free necessary domain obstruction

CAP_SCOPE native run is INFEASIBLE even without the37-input cap. Original
full-model and domain<=37 experiments are unchanged. The first unary-counter
proof jobs both timed out at120s; their reporting then failed while trying to
hash nonexistent checker logs. Record those failures explicitly, no exclusions
from them and no rerun of those jobs.

Fresh proof representation:83labels each select exactly one of14nonempty proper
subsets of4states, one-hot encoding. For every observed directed bigram x->y,
forbid every assignment D_y subseteq D_x. No cardinality counter, input alphabet
cap, initial state, state reversibility, hidden word tie or chronology. This
same necessary implication was independently declared in CAP_SCOPE.md; the new
representation is to certify it, not to rescue an evaluated cipher fit.

One Glucose4 DRUP-emitting job with120s cap. This proof emitter is single-threaded;
the discovery and recovery jobs already used16workers. Save native stats/status
even on timeout. If UNSAT, run local drat-trim with60s cap and pin its binary.
Independently regenerate every CNF clause, verify both known source domain
assignments, enumerate all14domains/forbiddenpairs, and pin proof/checker hashes.
Control has identical bigram set and hence identical formula; do not repeat a
proof search and count it as independent evidence. All data fully exposed.

If independently verified, the result excludes any deterministic locally
decodable<=4-state machine that guarantees no adjacent identical outputs for
every allowed input pair. It does NOT exclude such machines when the text or
input restrictions are responsible for avoiding doubles. Additional hidden
history is part of the state count. No general no-repeat premise or real cipher
mechanism is inferred. No plaintext/key/language recovered. Sole1036target
corpus, zero-based/header-inclusive/half-open, no old workspace dependency.

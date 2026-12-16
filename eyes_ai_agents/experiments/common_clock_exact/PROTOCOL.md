# N166: certificate-bearing exact common-clock support-union feasibility

Frozen before source generation or native search. Same N165 model:
q(c_m[t])-t mod83 belongs to one arbitrary S<=37, q arbitrary permutation,
same initialclock allpanels, allfirstordinary, prefix688/full1036 retained.
No plaintext, alphabet-order, header or language assertion. N165's heuristic
59errors is not exclusion. N136 relaxed separately translated perpanel timing
patterns and lost key/phase consistency; here ALL occurrence times for each raw
label are collected across panels and the SAME q label translation is used,
with all translations DISTINCT. This is exact for fixed common clock, not that
old projection. Nonzero common step/base equivalence is N165's coordinate proof.

For rawc, T_c={t mod83: c_m[t]=c inprefix}. Possible support contribution at
rankr is P_c(r)={r-t mod83:t in T_c}. Search chooses distinct r for all83labels
while union(P_c(r)) has size<=37. First anchor=max|T_c|, smallest raw tie; fix
its rank0 WLOG by global q/S translation. Previously inspected actual summary
has largest T size15; no search outcome yet. Remaining labels ranked by decreasing
|T| then raw. At node examine first4remaining labels' domains (allunused ranks
whose union fitscap); any emptydomain certifies subtree infeasible. Otherwise
choose smallestdomain, raw-rank-order tie; branch by(union size,rank). Memoize
UNSAT states only (remaining labels,used ranks,S), no domination/hidden cuts.
Empty-pattern labels completed in the same rule, no missing-symbol assumption.

Budget EACHcase:20million evaluated rank/union tests,250000entered states,
60s safetybetweenstates. Allcases samebudget. UNKNOWN/partialtree NOT exclusion.
SAT fullprefix witness q/S replayed independently, normalized afterward to
q(raw0)=0; may be a spurious key and is NOT blind recovery. Freeze then evaluate
suffixmembership, not plaintext. UNSAT only if complete DAG certificate:
every allowed branch points to proved child, or explicitly empty variable domain.
Checker reconstructs every contribution via literal position sets, verifies all
83ranks/coverage/state transitions and acyclic memo references. No native flag
alone becomes exclusion. Proof size bounded by statebudget, gzipJSON artifacts.

Preflight32 n5 cases compare complete feasibility against ALL120 q permutations,
validate proof or witness. Fresh full1036 common-clock supplied-key sources
166001/K26 and166002/K37, no output conditioning except explicit previous-output
carrier rejection, no resampling/coverage conditioning. These are compatibility
positives, not blind historical-key recovery tests. Run both under samebudget;
UNKNOWN remains recorded, cannot license false absence. Then actualprefix and
two N165 prepared N44 matched controls0,1 plus two global rawrenamings166100/101.
All7 native cases and32tiny cases fixed, no postfailure scope/limit changes.
Globalrenamings exactinvariance, matchedcontrols preserve copies/histograms and
no-doubles; neither unknown outcomes nor shared obstructions yield pvalues or
independent replications. Certificate validity, not target/control rank, supports
an exact scoped rejection. Positive unknowns do not overrule a checkable proof.

Independent checker imports neither producer nor search: original corpus/688
prefix position extraction, set contributions, source RNG and physical wheels,
controls hashes, tiny exhaustive oracles, complete proof/witness. Three damaged
actual input/pattern/status-or-proof artifacts must fail. Store source/input/
parameter/code/control/key/certificate hashes, native counters and exact UNKNOWN
limits. No SAT result claimed to identify q/S or meaning; no native or historical
code execution. Experiment implementation only, outside core.

data/corpus.json sole actual corpus full1036 unchanged SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Positions zero-based/header-inclusive/half-open. All target already exposed,
prefix688/suffix348 retrospective, no untouched forecast. Scope excludes only
this ordinary-first commonclock<=37 family if prefix UNSAT certified; not
panel-specific phases, variable clocks, headers removed or other ciphers.
Ledger afterward, python -B verify.py before baseline claim.

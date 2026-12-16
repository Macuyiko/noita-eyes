# N213: symmetry-reduced joint solver fails source recovery

**All four native fits time out without a key at120seconds each.** Two fresh
independent mechanical sources and two matched diagnostic controls, one query
each, 480.027080seconds total. No model feasibility/exclusion, plaintext,
language, key or solution is established. Actual Eyes fits remain UNRUN.

| View | Named variables | Ordinary clauses | Parent wall seconds |
|---|---:|---:|---:|
| source0 | 7138 | 50639 | 120.016083 |
| control0 | 7138 | 55419 | 120.003963 |
| source1 | 6972 | 53422 | 120.005168 |
| control1 | 6972 | 57862 | 120.001866 |

Each formula also has165native cardinality constraints and6806primary variables.
The extra332or166variables encode exact prefix ORs for cycle-coordinate gauges:
cycle first slots contain their least-index tokens, and equal-length cycles
have increasing minima. N212 proves that every key has such a representative.
No valid mechanism is removed by this gauge, and no extra key is supplied.
Correct gauge preservation does not establish practical solver improvement.
N211 used different fresh source keys; this is not a causal speed comparison.

As before, this diagnostic supplies TRUE initial top and TRUE reserve cycle
lengths. The fresh types are [2,4,15,61] and [18,64]. Ordering q and support S
are unknown and searched jointly. The underlying model is the N188common reset /
IVswap/no IV rotation/non-top body emit-swap then arbitrary reserve permutation /
global support<=30. Worker inputs contain only m/cap/cyclelengths/prefixevents;
no q/S, raw suffix or language information. Native positives would have frozen
before suffix evaluation; no candidate exists here and no suffix was evaluated.

Global relabelings have identical indexed input files. This record intentionally
does NOTfit them a second time. Transport checks are prepared and remain
UNRUN_NO_SOURCE_WITNESS for both because the corresponding sources have no
returned key. They are invariance cases, not independent fits or recoveries.
Both source and control native jobs receive the SAME120seconds. Controls shuffle
token prefixes/suffixes separately and invert ownership, preserving IV and split
counts, not all raw motifs/all-head structure. No Noita significance is inferred.

Independent preflight COMPLETED BEFORE full fits:45760completeprimaryvaluations,
23552explicitauxiliaryassignments,8localORtruthcases,32tinycompletepermutation
oracles(19SAT/13UNSAT),64nativeBoolean,128signednativecard and32nativetiny cases.
All SATprimary+auxwitnesses,2054full physical source body cells, complete known
source clauses/cards, fresh RNG and canonicalized q/S are checked independently.
N212proof artifacts are hash-linked, not rerun or counted as new recovery.
Six damaged formula/key/aux/payload/timeout/suffix receipts rejected. The suffix
negative uses a labelled supplied-key fixture, not a nonexistent native key.

Runtime zero-budget never launches; spin and hardPHP30into29 workers are killed
and reaped; batch exits0. A hash-bound independent preflight receipt guards all
full launches. The final checker was implemented before that receipt. All four
full workers load their complete formulas, enter one plain Minicard.solve(),
and remain inside it until the parent deadline. All are killed/communicated/
reaped. Queries4entered/0returned, native statistics UNAVAILABLE, not zero.
No budget extension, retry, assumption, limited-budget API, phase retuning,
learned-state reuse or target admission. All parents/checkers terminate exit0.

Native runtime Python3.13.11/PySAT1.9.dev17 is the existing persistent N211
environment, with exact hashes verified before admission. Base encoding and
supervisor are BYTEcopied; worker additionally records positive auxiliary bits.
The independent checker imports no producer/solver/model. It rebuilds modular
cycle offsets, all literal constraints/IDs/counts/digests, source/control/global
lineage, known keys, process budgets/commands/logs/results, auxiliary projection
and all gate conditions. Final audit PASS_N213_JOINT_CYCLE_AUDIT, SHA256
a69a0ec41dc8e8c9e3a8b4354ded91c606ba1d69048dc5f4b840ba313ce71732.

Actual sole1036cell data/corpus.json is used ONLYfor original lengths/integrity,
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Synthetic fits use679bodyprefix cells+9IV normalization,348suffix excluded from
every worker and fitting/selection. Bodyt=fullpos-1, zero-based/header-inclusive/
half-open; actualdata previously exposed. Exact input/physicalkey/normalizedkey/
formula/code/runtime/log hashes are in the JSON artifacts. Full false results
would remain UNSAT_UNVERIFIED, never exclusions. None was returned here.

This leaves the direct joint inference problem unresolved. More unchanged
native time or treating an oracle model as established Eyes structure is not
justified by these results. Earlier failed gates remain unchanged and the
Eyes puzzle remains unsolved.

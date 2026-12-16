# Four-selection rule captures every discarded refinement proposal

A compact exact local predicate rejects all22actual layouts and all32
source1layouts discarded by N767, including a certificate using active
addresses alone for each. Both known full source keys pass all2000 windows.
This replaces the need to discover THOSE violations one proposal at a time;
it does not recover a key, establish the mechanism, or prove faster global
search. The54layouts are already exposed, dependent diagnostic examples.

## Exact local model

Take four selected card triples followed by a current target triple.
Allow any incoming order of the9 cards, and do not require that the earlier
four inputs were allowed. Only the final input must avoid012/013/034/345.
This is an exact local relaxation of the80-command moving-blank recipe,
not a full-history or equal-word model.

For card c define the four-bit score

    score(c) = membership(c,oldest)
             +2*membership(c,next)
             +4*membership(c,next)
             +8*membership(c,newest).

Four stable extractions order the cards by non-increasing score. Cards
with equal scores retain their incoming relative order. Because that
incoming order is unrestricted, ANY order within a score tie is possible.
Thus an allowed final head exists exactly when some order sorted by those
scores puts the current target at an allowed position triple.

The CNF encodes one final card permutation, links its score/selection bits
to the five input triples, enforces adjacent non-increasing scores, and
forbids the4excluded selection patterns. No nine-card initial permutation
or four intermediate head permutations need be searched explicitly.

Standalone n9/L4 predicate:171variables,2410clauses, including45 input
membership bits and explicit3-of9 constraints. If those input bits are
already triple-chart variables with cardinality guaranteed, the local
attachment needs126auxiliaries and1600clauses. This size is not a speed
claim: attaching all1000windows would still add1.6million clauses. No
such full native key search was run here, and embedding variable allocation
requires a valid nonoverlapping caller-supplied start offset.

## Exhaustive and physical checks

|Check|Result|
|---|---|
|All1000five-card/two-selection cases versus explicit initial-head oracle|Agree|
|Given source718000's1000length5windows|All SAT|
|Given source718001's1000length5windows|All SAT|
|N766fixed five-triple negative|UNSAT, proof accepted|
|N767actual22discarded proposals|22/22rejected, all with active-only witness|
|N767source1's32discarded proposals|32/32rejected, all with active-only witness|

The five-card oracle tries the120possible initial orders, stopping when
it finds an allowed witness, and exhausts them for negatives. Each SAT
oracle case also yields an independently checked full CNF assignment.
For source windows, the checker follows actual card lists from the given
initial frame and constructs satisfying assignments directly. These are
known-key soundness checks, not unknown-key recovery or predictive tests.

The negative is the exact N766four-selection certificate, with all45
membership bits supplied as units. Glucose4produces a DRUP proof; the
existing hash-pinned Cchecker accepts it. A separate plain-Python auditor
regenerates the CNF and verifies all47added lemmas by reverse unit
propagation, ending in the empty clause. It retains deletion-marked clauses
whose validity was already established; this is sound and makes no native
proof-checker code an audit dependency.

## Coverage is not new cipher evidence

For each of the54saved proposals, the same fixed length4predicate scans
every length5initial-slot-token window. No length, coordinate route or
alphabet was adjusted after the results. The checker independently rebuilds
ordered card blocks, possible selected positions, all first rejection
coordinates and active-address status. It verifies the earlier model hashes
and exact actual-corpus identity. Active-only rejection covers all filler
assignments for that proposal; full-chart rejection alone would not.

This demonstrates that the discarded proposals contain short physical
obstructions. It is not54independent validations of the cipher, a control
p-value, a family exclusion or evidence that the remaining search is easy.
The original given-stutter branches and three equal-input word hypotheses
are not promoted to truth. Earlier native UNKNOWNs and failed full-key
recovery controls remain unchanged.

The predicate is NECESSARY for complete physical legality. It does not
enforce a common incoming frame across windows, long-range history or the
retained word identities. A chart passing it must still undergo those checks.

## Receipts

Producer19.368s, below180s; no unknown-key solver or time extension.
Independent standard-library checker PASS. Exact corpus/source/layout/code/
plan/CNF/proof hashes are in result.json and audit.json. Previous research
receipts are read only; no old workspace is executed. The existing DRAT
executable's hash and source hash are retained for its producer receipt.

All1036canonical cells loaded unchanged; sources and rejected proposals are
explicit separate diagnostics. All target data were exposed, no holdout or
language assumption. Positions zero-based/header-inclusive/half-open;
each local window contains four preceding selections and one current target.
No plaintext or historical key is claimed.

# N62 — all periods1..83 for a shared clock, arbitrary wheel and phase table

## Model and reason for a distinct test

N30/N61leave arbitrary sharedK[t]UNKNOWN; N32's free future phases were not
identified by a compatible prefix wheel. Add a named global TIMEconstraint,
not another N61root/iteration: K[t]=K[t mod p], pANYinteger1..83, while keeping
qANY83permutation, common reset, all first symbols ordinary, and
    (q(c_m[t])+K[t mod p])mod83 in[0:30).
All p phase entries arbitrary, no fitted generator coefficients, plaintext
equalities, language, panel phases, omitted headers or changed active-window cap.
This periodicity is a HYPOTHESIS, not independently established construction.
N61's free-phase UNKNOWN and N31/N32failures remain unchanged.

This family contains all clocks that are functions of tmod83, including ANY
polynomial overZ83of ANYdegree, because f(t+83)=f(t). N27tested only constant-step
clocks at a different cap; it did not test arbitrary periodic tables. Periods
over83, genuinely aperiodic clocks, feedback, noncontiguous supports and other
reading/header policies are OUTSIDEthis test. Do not promote a subset rejection
to a broad clock/cipher exclusion.

## Frozen test, falsifier and budgets

Load the complete canonical1036cells, build each panel's floor(2n/3)prefix
(688cells). For periodpjoin ALLdistinct raw labels at training coordinates
whose zero-based positions have the SAMEresidue modp, including positions from
the same panel. A shared phase for that residue is equivalent to fitting their
qpositions inside one length30cyclic window. No inferred equal plaintext.

Represent folding as explicitly named virtual constraint rows of at mostp
cells, preserving every688prefix cell EXACTLYonce. Virtual rows are not a
replacement corpus or benchmark. Independently audit the folded graph against
literal source coordinates/residues. The348suffix cells are NOTconstraints.

For EACHp1..83ascending, run UNCHANGEDN61necessary test: degree/common-closed-
neighbor capacities, deterministic max-degree/numeric root, distances1..41,
literal two-anchor column projections and ALL83variable matching/Hall proof.
4000matching calls PERperiod, same one-pass rule/no root change/refinement.
At most332000calls per dataset. Run ALL83periods even if others rejected;
do not stop at an apparently promising period. EXCLUDEDrequires exact degree
or complete static/Hall distance certificates. Survivors UNKNOWN/not keys;
an exhausted call budget UNKNOWN_BUDGET. All-period exclusion is only the
finite UNIONof these83specified families. No native solver/time-limit claim.

Pre-execution implementation clarification: the degree failure may short-circuit
BEFOREallocating the more expensive distance tables, since it is already N61's
first logical rejection step. Retain identical N61assessment fields, root and
certificate semantics; compare this path to the immutable N61engine on ALLtiny
fixtures. This is a performance implementation of the same bound, not another
root, model, budget, selection rule or post-outcome refinement.

Implementation falsifier: any supplied periodic key is pruned at its true
period/gauge, folding changes cell count/source mapping, a tiny full q/phase
oracle contradicts an exclusion, or a certificate/witness fails =>INVALID_TEST,
no actual test. Passing proof gates is not unknown-key/meaning recovery.

## Calibration/recovery/control checks before actual tests

Seed(role,i)=first4SHA256bytes big-endian of N62|2026102962|role|i masked31bits.

1.64n5fixtures. i0L2,p1,A=B=[0,1,2], where free independent column phases are
  compatible but repeating one phase is impossible. i1..31Random(seed('tiny',i)),
  L=1+i%2,p=1+i%5,two rows length7uniform0..4. i32..63same RNGdraw q=sample5,
  Ktable puniform phases then plaintext slots in panel/position order uniform
  0..L-1; raw=q^-1(slot-K[t%p]). Tiny doubles retained, not replaced.
  Independent oracle exhausts ALL120qand checks all5phase choices at EACH
  residue directly from original coordinates. Record compatible qcount and
  full key-table count via product of per-residue phase-choice counts (factorized
  exact counting, NOTa claim of explicit enumeration of every phase table).
2.32fresh full1036cell positive streams, periods fixed in THISorder:
  [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,
   59,61,67,71,73,79,81,82,83,1,4,8,16,32,64,80].
  Random(seed('positive',i)) draw q=sample83then arbitrary Ktable lengthp,
  phases uniform0..82. For each panel/position choose uniformly among slots
  0..29whose raw output differs from that panel's previous output; at mostone
  slot is forbidden. No retries, key/coverage replacements or discarded cells.
  This conditions synthetic numeric plaintext SLOTSon no doubles; it is not
  meaningful language or an assumption that every periodic key forbids doubles.
  Run the same frozen4000call test at the supplied true period. Require survival
  and every transported true folded-distance assignment valid; retain full
  q/K/p/plain/raw hashes. No exact unknown-key recovery claim.
3.For each positive, known q/Kdirectly replay ALL1036cells using K[t%p]. Prefix
  contains every residue at p<=83, but raw-label coverage may be incomplete;
  keep all83matching variables. Coverage does not trigger replacement.
4.Reuse N61's independently checked matching engine/budget fixtures. Additional
  negatives reject wrong residue, missing/duplicated source cell, wrong phase
  reuse, invalid original-coordinate graph certificate, a missing period in an
  all-period exclusion, and UNKNOWNpromoted to compatibility/exclusion.

Then analyze canonical data and SAME16N44count/context/equality-preserving
controls. Every dataset gets ALL83periods,4000calls/period, same root/stop/rules.
Controls keep named panel/split histograms, within-panel equality patterns,
no doubles and all534N15pinned values; no resampling. No significance or positive
mechanism inference from all controls rejecting too. No target seed/letter/
language fitting or new HTTPacquisition. Key/phase tables remain hypothetical.

## Independent audit and preservation

Reuse N61engine ONLYas an immutable/hash-bound finite necessary test. New
independent checker imports no producer: reconstruct residue columns from
original (panel,t), validate every virtual-row cell exactly once, all period
coverage/status/budget/source hashes, and every degree/Hall/matching witness
with N61's separate literal set/phase checker. Degreerejections additionally
carry59source-grounded neighbor witnesses in ORIGINALcoordinates with equal
residue. Verify original symbol values/no self-edge/residue equality/distinctness.
Tiny periodic oracle and full periodic generator are independent implementations.
Every positive q/K/p replay and true gauge checked. No assertion of independent
human review or every internal augmenting-operation replay.

Preserve N61outputs/UNKNOWNs and previous failures. New writers refuse overwrite;
per-period transcripts storedgzipwith hashes. No post-outcome period/cap/phase/
root/header selection. A mathematically finite rejection is conditional on
the stated model, not a recovered actual mechanism or plaintext.

Sole analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
all ciphertext positions zero-based/header-inclusive/half-open. Source positions
and residues explicitly distinguished; all target data previously exposed.
Full input/code/primitive/key/control hashes retained. Add scoped ledger entry,
review ledger-only manifest and run python -B verify.py. The complete actual
mechanism/key, meaningful nine-panel plaintext and independent distinguishing
validation remain the active objective; do not close it for this finite test.

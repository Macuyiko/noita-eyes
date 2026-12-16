# Zero rotation fails the fixed-partner alternation requirement

The original Naugam S=0guaranteed-no-doubles branch cannot encode this
corpus, for ANYD=1..82and ANYpositiveK<=min(D,83-D), with arbitrary initial
deck and arbitrary input words. This includes an unrestricted first nonce
head0..82and even unrelated initial decks for the panels. No English,
alphabet order, common plaintext, guessed words or key assumption enters
the ciphertext obstruction. This does NOT exclude S!=0, overlapping read/
partner windows, unlikely-bigram explanations or the general cipher family.

Proof: with S0the body updates only swap h with h+D. The read windowR
and shifted partner windowR+Dare disjoint under the stated bound. Thus
all body operations toggle FIXEDDISJOINTpairs of slots. After any first
swap, each label belongs to one fixed pair, and the outputs from that pair
must alternate c,d,c,dwhen all other labels are ignored. A repeated label
needs the SAMEpartner label between every pair of consecutive occurrences.

Short E1certificate: card49occurs at raw23,49,59. The symbol sets in
E1[24:49)and E1[50:59)are DISJOINT:

* First gap: [0, 1, 13, 14, 19, 21, 26, 40, 42, 44, 47, 48, 51, 63, 65, 70, 80, 81, 82].
* Second gap: [3, 5, 24, 31, 33, 43, 59, 67, 72].

Its fixed partner would have to appear in both gaps. No label can do so.
This alone refutes the stated family; it does not depend on searching
initial decks or reading particular characters. Complete per-partner
failure certificates are also stored for the first zero-mate label in
each panel. All9panels have zero-mate repeated labels; counts E1:4, W1:5, E2:3, W2:3, E3:7, W3:5, E4:6, W4:3, E5:3.
Those overlapping/panel witnesses are not statistical replications.

The predicate checked ALL311repeated-label domains over all9panels, with
all82other possible partners per label, including absent labels. For each
forbidden partner, two adjacent identical outputs in its two-label
subsequence certify failure. Independent audit instead counts candidate
partner occurrences between consecutive c, and before/after its endpoints;
every binary subsequence decision/certificate agrees. Full affine relabeling
7c+11 preserves all mate graphs; this is a correctness invariance, not a
statistical null or language evidence.

Calibration BEFOREactual:24848small positive physical traces, including
ALL120five-card roots/allallowedD/K/all5firstheads/alllength4bodywords,
and seven-card identity/reverse roots with the corresponding complete
offset/head/bodyword enumeration.15448traces start outside the ordinary
readwindow. True postnonce partners always alternate. Card names on the
seven-card roots are relabelings, not independent statistical samples.

One seed908000full1036-shaped supplied source n83D41S0K41/nonces41..49
has ALL83labels in its BODYunion across9panels, while every true pair
alternates. Entire root,1027body inputs and ciphertext independently
regenerated/replayed. Thus 'all83labels occur' alone does NOTexclude S0
when the first nonce can access all83positions; a missing inactive label
can be swapped into a body pair. The actual pair-pattern contradiction is
stronger and remains valid for arbitrary public first heads. Supplied
source is not a recovered historical key or a blind key-recovery control.

Boundary negatives were frozen separately and found quickly:
n5D1S1K2identity/[0,0,1,1,1,0,0,0,0] emits
[0,4,1,3,2,1,3,2,4], which has no possible partner for4despite satisfying
universal-no-doubles. Rotation breaks the fixed-pair premise. Separately
n5D1S0K2with overlapping read/partner windows also has a zero-mate body
after a valid input sequence. Both independently replay. Do NOTextend the
theorem to either boundary. No source/parameter resampling, solver or key
search occurred. Runtime0.189s<60s; exact hashes in result/audit.

N500already performed the basic all6806offset repeat screen; it was NOT
rerun here. Its single-card relations permit mutually inconsistent partner
labels. N908uses a fixed-partner consequence specific to S0/disjoint swaps,
with a direct current-corpus certificate. N884/N907one-card projections
likewise are necessary relaxations, not a full key construction.

Full sole corpus1036hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
The first cell is retained in the corpus and modeled as an arbitrary first
swap, then omitted ONLYfrom the body alternation predicate at explicitly
raw[1:n). Positions zero-based/header-inclusive/half-open. All target data
previously exposed; no blind prediction/pvalue/plaintext/language/solution.
Original broader puzzle remains unsolved.

Commands: uv.exe run --no-project python -B
experiments/naugam_zero_rotation/run.py, check.py, report.py.

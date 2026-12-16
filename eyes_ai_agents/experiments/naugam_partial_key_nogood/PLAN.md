# Extract a sound forbidden partial initial deck from the N834 extension failure

Fixed Naugam83/D33/rightS8/K41, first raw cell external. Sole actual corpus
data/corpus.json loaded in full1036 cells. N834's completed key is frozen.
W1 raw[1:52) has32 distinct labels, all already in N834's fitted E1/W1
raw[1:50) region. Its raw51 failure therefore cannot be repaired by permuting
the other51 labels while fixing these32 initial positions. This is a conditional
root-assignment rejection, not a cipher-family exclusion or statistical finding.

Define a sound marked-card relaxation: track m chosen card identities and their
positions exactly, initially fixed by the frozen key. When output is marked its
read head is forced. Otherwise allow any head in0..40 not occupied by a marked
card, forgetting the identity/consistency of all unmarked output labels. Apply
the exact physical swap/rotation to marked positions. UNSAT of this relaxation
certifies that no full initial deck extending those marked assignments can
produce the specified ciphertext prefix. SAT is only a projected path, not a key.

Budget: one deterministic greedy deletion pass through the32 W1 labels, ordered
increasing occurrence count then card ID. Each candidate maximum100000 states
per forward layer and3s native wall, no retries/cap escalation. Delete a binding
only on complete empty-layer UNSAT. Retain on SAT or UNKNOWN. Then certify the
final retained set independently in Python using literal wildcard-head expansion.
No claim of minimum-cardinality nogood; even inclusion minimality needs all
remaining single-deletion tests proved SAT without UNKNOWN.

Controls/preflight:60 tiny p5/p7 cases compare native full layers against exact
Python marked-state sets, then enumerate all consistent full initial-key
completions to verify relaxation soundness. Use W1 raw[1:51) as a physical
positive at the same frozen key; all marked sets must permit that valid path.
Four frozen global label-renaming controls must preserve final empty-layer proof.
These are soundness/invariance checks, not independent null replications.

No SAT recovery run, parameter/source selection, cipher/plaintext assumptions
beyond fixed model, or held-out prediction. Actual failure data already exposed;
nogood selected posthoc from that frozen witness. Record full input/key/code
hashes and raw zero-based/header-inclusive/half-open coordinates. Preserve N834
key and extension report; do not refit or rewrite them. A small valid nogood may
guide later identifying inference; its size alone is not a recovery guarantee.

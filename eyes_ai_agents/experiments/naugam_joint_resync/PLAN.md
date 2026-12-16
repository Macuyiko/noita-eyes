# Joint early E1/W1 reset compatibility

Model: exact83-card Naugam D33/rightS8/K41, common arbitrary initial deck,
first raw symbol external. Sole actual input data/corpus.json loaded in full.
Primary explicit local question uses E1/W1 raw[1:50), not full-message fitting.
Same state after raw[1:25), both divergent raw[25:29) words have net rotation
R^4, shared raw[29:33), both divergent raw[33:37) words netR^4, then shared
raw[37:50). These reset hypotheses are not ciphertext observations. N828 found
the separate divergent four-cell pattern pairs compatible only with pureR4;
it did not combine their entry decks, intervening bridge or prefix reachability.

Model these joint physical paths as a merged DAG with exact selected-card
position updates. Every observed card gets a distinct root position; unused
cards can fill unused slots. The full four-head identity library (2241 words)
enforces each reset, independently validated against literal83-card updates.
No plaintext equalities beyond deterministic identical paths, no language.

Budget: two fresh controls833000/1, each60s CP-SAT native/90s external guard,
then actual120s native/150s external guard only if both controls return verified
physical SAT witnesses. All calls16workers, search progress logged; no hints,
parameter/seed retries or budget escalation. Tiny physical/source known-key
checks precede unknown calls. External subprocess guard required.

Controls are physical49-input forks with a shared24-input prefix, two divergent
four-input reset regions separated by four common inputs, and13 common trailing
inputs. Fresh random keys; reset words uniform from the fixed library, common
inputs uniform0..40. They preserve the hypothesized resync architecture, not
all target ciphertext coincidences or its source unknown. Gate establishes
compatibility-search capability only, not recovery of the planted true key.

Falsifier: verified actual UNSAT excludes this exact joint reset/window model;
UNKNOWN is inconclusive. Actual SAT must reconstruct/freeze an83-card entry key
(unseen labels fill ascending slots deterministically), replay all98 selected
cells and both full-state resyncs. Then decode actual E1/W1 unfitted raw[50:end)
once with this frozen key and report first illegal read; no refitting. This is
extension testing, not plaintext-supplied ciphertext prediction. All evaluation
data were previously exposed. No claim of full-corpus key or solved mechanism.

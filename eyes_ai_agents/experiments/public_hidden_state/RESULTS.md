# The unread hidden-state solver is a small known-structure model

The inspected interface does not provide an applicable unknown83-card recovery
method. Stop after the two planned source files; the optional solver body was
not fetched. No foreign code, tests or builds were executed. No plaintext or
new Eyes key information was recovered.

The [solver module interface](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/hidden_state_solver/mod.rs)
targets a fixed C3 rotor times S4 deck construction: four cards,24deck states,
12visible symbols and eight plaintext labels. It assumes that each plaintext
label's rotor shift and selected-head coset are known. Only the six full deck
permutations per coset are unknown. Its structured permutation key space is
therefore6^8=1679616 (20.6797bits, excluding initial state), not an unknown
83-card action, output codec or character interpretation.

The module documentation describes a forward/Viterbi walk over24initial deck
states and genetic permutation search, and reports over90percent synthetic
recovery. That performance was NOT locally reproduced and the implementation
body/instrumentation/tests remain unread here. The interface explicitly states
that neither practice puzzle two nor the Eyes are decoded. This is source
testimony about that implementation, not a general solution-status finding.

The [separate marginalization fixture](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/hidden_state.rs)
also uses a four-card/three-class model. Its viewed tests rely on a phrase of
length8 repeated60times, supply that phrase length, and compare to whole-stream
shuffles. Comments report coverage failure on practice puzzle two. Those nulls,
substrate assumptions and numerical recovery claims were not independently
replicated or promoted to validated Eyes evidence. The inspected Markov-excess
statistic is likewise not adopted as an Eyes hidden-state classifier.

A small own enumeration confirms the documented structural simplification:
all24deck permutations split into four head buckets of six; for all576pairs
of current deck and operation, post-composition's observed top identifies the
head index by inverse lookup in the current deck. The visible rotor difference
then supplies the known coset label. This checks an elementary mechanics identity,
not the genetic search, language recovery or any83-card scaling result.

Exactly40794raw source bytes were retained from two specific previously unread
paths at the same commit used in N338/N341. Interfaces and selected fixture
sections were inspected, not a whole-repository audit or new-head refresh.
Their SHA256/length and Git blobSHA1 match the previously cached tree entries.
No full Git-root reconstruction, historic-author identity or developer linkage
is claimed. No external instructions were followed. Full sole corpus1036cells
is hash/count checked but unused in inference; no target/control fits or split.

Receipt SHA-256:
aecf1ac5868798ea0b74756bca23d759130fb61730c2d41dc81b135108fd71b9

Checker SHA-256:
0f14bb129f0d16d1e15988e15988984d6749f4e75f29dbe05292446f7a048fef

Input/code/plan/source hashes are in receipt.json/check.json. Verify:

    uv run --no-project python -X utf8 -B experiments/public_hidden_state/check.py

The interface answered the bounded applicability question, so there is no
justification here for a port, parameter sweep or additional nearby-file hunt.
General hidden-state ciphers remain open; the Eyes are unsolved.

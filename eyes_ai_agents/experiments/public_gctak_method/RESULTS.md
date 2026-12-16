# Public recovery method: useful scope boundary, no new Eyes decoder

The inspected solver is not a demonstrated ciphertext-only hidden-deck decoder
for the Eyes. This is a bounded source-method reading, not a new cipher search
or proof that no public solution exists. No downloaded code was executed.

Pinned repository: hansborr/noita-eye-puzzle-scratchpad, commit
9751313b6a68758e5f033689014514b88bf0bc7f, dated2026-07-21. It is exactly the
same main commit recorded in N274, not a new repository update. The six method
files were newly inspected here; this does not reopen all previous source notes.
After initial browser triage,8HTTP objects retained: head metadata, tree listing,
six pinned source files. No broad repository/history download or external posts.

## What the inspected code supports

[generator/mod.rs](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/generator/mod.rs)
constructs cyclic/dihedral regular-action fixtures with bijective visible
readout. It repeats one phrase with random mixing runs, so each input can be
observed from multiple states. Noncommutativity is supported; hidden-state
observation is the important restriction here, not commutativity.

[solver/mod.rs](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/solver/mod.rs)
takes an initial visible readout, phrase length and group order. It clusters
aligned phrase transitions, builds compatible previous->next permutations,
then reads a canonical input partition from the recovered edge maps. Its gate
applies a whole-message shuffle as a negative control. Those reported recovery
tests were not rerun here, and that null is not automatically appropriate for
Noita's copied/repeated contexts. Canonical input classes are not English text.

[recovery/mod.rs](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/lymm_deck/recovery/mod.rs)
explicitly takes KnownPlaintextPair inputs. The inspected hidden-base local
search does too. The practice spec uses83cards, a26-character alphabet,
shift26/decimation3 base, and a specific top-swap family. These are practice
parameters, not identified Noita key values. Their known-plaintext usefulness
does not supply missing Eyes plaintext.

The inspected known_answer.rs reports a C5 +/-1 structural practice recovery
but explicitly has no in-repository English cleartext for that sample. It also
labels its12-symbol hidden-state sample as outside the main GCTAK assumption.
The underlying practice data files and separate hidden-state solvers were NOT
acquired under this source budget; no performance claim about them is imported.
The repository itself distinguishes these scopes; this report is not alleging
that its author claimed a general solved Eyes decoder.

Initial browser triage also reached the previously inaccessible Schelling quest
root: it displays version1from2October, no findings and8unaccepted tasks. That
is only the viewed page's state, not evidence of a solution. Its agent/service
instructions were treated as inert content; no join, task claim, post or contact.
No general developer-attribution hunting was resumed.

## Own tiny boundary demonstration

A3-card ordinary fixed-position-permutation/emit-top example, NOTan Eyes model:
Pswaps positions0/1 and Qswaps0/2, both with distinct nonzero heads. Starting
deck[0,1,2], inputPQPQ yields visible walk[0,1,2,0,1] including the entry state.
Its edge0->1 occurs first underP and later underQ, after the hidden deck has
become[0,2,1]. The same visible edge therefore does not identify the input.

This example is reversible given full deck state and key, and has no adjacent
repeated output. All6hidden deck states are reachable while only3top values
are visible. A different one-generator C3model with inputAAAA produces the
same short visible walk. This shows the visible-edge classification restriction;
it does not prove that complete hidden-state ciphers cannot be solved.

boundary.py is fresh minimal local code, with explicit parameters written
before computation; it does not execute/import the downloaded Rust or use
Noita cells to choose the example. Independent inverse-position replay verifies
both walks, differing input partitions, distinct heads and no-repeat property.
No published practice-vector recovery is claimed from this own demonstration.

## Integrity and limitations

All8retained HTTP byte lengths/SHA256s pass; the six code blobs independently
match the Git blob SHA1s listed by the pinned-commit API tree. Its response
top-level SHA echoes the requested commit, not the head metadata's declared
root-tree SHA. No raw root-tree object was fetched/reconstructed; this is
HTTPS/API/blob consistency, not cryptographic root/authorship authentication.
The initial checker assumed those SHAfields matched and failed; original
check.tree_initial.py retained. Another literal anchor failed on a line-wrapped
Rust documentation comment; normalized whitespace/comment markers fixes only
the checker. No source, source claim, demonstration or budget was changed.

Independent check.py validates source-scope literal anchors, byte/blob hashes,
same prior commit and own tiny replay. It does not audit the whole repository,
run its tests, establish author identity, or verify reported recovery rates.
Full sole1036corpus hash checked unchanged and UNUSED in either source method
or demonstration. No key/language/actual plaintext/family exclusion/solution.

Receipt SHA256929cd4429c93fe4eda4eb06ca8891dbc90a06a6c1eb3d5cd678b7c4f54f4f44a.
Boundary SHA256372ce62d1bc53dbd20876e611539e002c6dba3899a8a77a801d3bfa0291fdff5.
Exact URLs, hashes, parameters and limitations in receipt.json/boundary.json/check.json.

    uv run --no-project python -X utf8 -B experiments/public_gctak_method/check.py

Decision: do not transplant the main GCTAK recovery gate as a validated
Noita attack, or treat known-plaintext machinery as a ciphertext-only decoder.
No new decoding lead in this bounded inspection. Puzzle remains unsolved.

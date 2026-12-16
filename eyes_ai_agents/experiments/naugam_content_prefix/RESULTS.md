# Conditional opening words: nine prefix fits, no decryption

An exact finite screen found9compatible phrase/layout/offset profiles,
covering6distinct(D,S)pairs. They are explicit PREFIX witnesses under extra
hypotheses, not a historical key or established English plaintext. All
survivors use the guessed A3opening `this is the `; that is a fitted guess,
not recovered text. No survivor uses D33S8 under this frozen guess list.

Frozen choices: A3(E1,W1,E2) one of `this is the ` / `those who seek `;
B6other six one of `the ` / `there` / `their` / `thus `. Exact spaces and
endpoints are in config.json. Eight fixed complete alphabet orders, sizes
31/37/63, also listed there. Alphabet order, language and nonce semantics
are hypotheses. Phrases were chosen AFTER seeing the common-prefix shape.
No word completion, new phrases, layout edits or rescoring followed.

64raw phrase/layout cases merge into56different used-head-word pairs.
Each was tested at ALL6889D/S values, including zero, WITHOUT a no-doubles
filter:385784profiles per dataset. Same selection budget for actual,
one supplied-key full-shape source, and affine-renamed actual. Each dataset
was loaded full1036; only declared prefix intervals enter this screen.

| Profile | B6guess | Layout index | Complete alphabet K | D | Right S | Body root bindings |
|---|---|---|---|---:|---:|---:|
| 1 | 'the ' | 1 | 37 | 23 | 74 | 12 |
| 3 | 'the ' | 3 | 37 | 23 | 74 | 12 |
| 5 | 'the ' | 5 | 31 | 49 | 72 | 12 |
| 7 | 'there' | 0/6 | 31/37 | 71 | 37 | 13 |
| 8 | 'there' | 1 | 37 | 15 | 37 | 13 |
| 9 | 'there' | 2 | 37 | 25 | 37 | 13 |
| 10 | 'there' | 3 | 37 | 15 | 37 | 13 |
| 11 | 'there' | 4 | 37 | 61 | 37 | 13 |
| 13 | 'there' | 7 | 63 | 25 | 37 | 13 |

Every table row has a bijective root and9distinct nonce heads that physically
replay all its assigned prefix cells. `actual_prefix_witnesses.json` stores
the conditional body bindings separately from chosen nonce positions and
arbitrary root completion. Only12or13root positions are forced by the body
words under these hypotheses. Even AFTER fixing the chosen nonce positions,
at least61! (~2^278.1)root completions preserve each shown
prefix. This lower bound says nothing about how many extend to all1036cells.
Unused alphabet characters do not identify K from these short phrases;
exactly identical used-head words were merged even when complete-layout
aliases have different K. No full key or plaintext has been recovered.

Why the screen is exact for these prefixes: within each class, identical
HYPOTHESIZED input words and shared CT avoiding all its nonce labels imply
no passive partner was read (N898first-encounter theorem). The root-rotated
reference therefore emits that whole known word. Its origin positions
q_t depend only on D/S and the known head word, binding root[q_t]=CT_t.
Both directions of the root bijection are enforced. A complete matching
assigns distinct nonce positions, respecting existing Hbindings and keeping
their +Dpartner origins outside the protected body origin set. Any unused
root labels may then be permuted freely. This is necessary AND sufficient
for the STATED prefixes, not for the full messages.

Actual:385775binding conflicts,0matching failures,9accepted. The whole
affine renaming c->(7c+11)%83 gave the same decision for EVERYcandidate.
That preserves all equality/prefix/nonce structure and checks label
invariance; it is not a statistical null or independent evidence for English.
Source:339389binding conflicts,2612matching failures,43783accepted,
including the planted trueD33S8/profile7. Different source/actual hit counts
are NOT a significance result: actual repeated-card structure influenced
the selected phrases and the source is a correctness/recovery control.

One seed904000, no resampling: known sourceD33S8/K37; nine-panel lengths
match full corpus. Fixed A3`this is the `/B6`there` heads, shared random
extensions retain A3length24/B6length5/B4length9/last3length20 opening
structure. Nonce/partner avoidance is constructed, remaining key and suffix
inputs seeded once. All83BODYlabels and37BODYheads occur, with no body
doubles. Root and ALL1027body inputs independently regenerated; full1036
physical replay checked. This control retains true parameters but does not
recover its original arbitrary root from the partial crib.

Independent audit recalculates EVERYcandidate using rotated arrays instead
of the producer's stationary origin array. Accepted prefix keys are all
replayed with independent stationary card positions:43801witnesses across
three datasets. Matching failures have deficient Hall sets; the producer
matching routine also agrees with brute force on all4096graphs on3left/
4right vertices. Hashes in result/audit/source_audit.json. Screen runtime
8.157s, below frozen120s; no native solver or tuning.

Post-screen diagnostic, explicitly NOT a pre-registered selection filter:
the known sufficient no-doubles condition K<=(D+S)%83<=83-K holds for one
of the LISTED complete-layout aliases: profile5/D49S72/K31, alphabet
`abcdefghijklmnopqrstuvwxyz.,!? `. It does not hold for the other listed
complete layouts at their listed K. This does not establish that condition
as the explanation of observed no-doubles, K31, this alphabet, these phrases
or this mechanism. Truncating/extending/rekeying alphabets would be NEW
hypotheses; no claim that other head mappings are excluded. Any full-message
test of a selected alias needs a separate frozen recovery/evaluation plan.

Full sole corpus hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All target data previously exposed; raw0based/header-inclusive/half-open.
A necessary/sufficient prefix match is compatibility only, no heldout
prediction or solution. Full puzzle remains unsolved.

Commands: uv.exe run --no-project python -B
experiments/naugam_content_prefix/run.py, check.py, source_check.py, report.py.

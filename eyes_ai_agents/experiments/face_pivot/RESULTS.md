# N702: concrete unread-pivot move rejects the frozen triple chart

The N699/N700fixed27-triple chart fails this rotate-and-swap recipe at24
places, all immediate adjacent normal outputs. This exact fixed-key rejection
holds for any initial deck/orientations, per-panel resets and any subset of
allowed readheads. It does NOT exclude another triple partition, the general
C3wreath family, or a different physical update. No partition was refitted.

First certificate: E1[81:83)=[72,54]. Both raw symbols belong to fitted triple
[33,54,72]. After reading the first, this recipe puts that card at the unread
pivot; the immediately following normal output cannot show another face of
the same card. E1[88:90)=[44,31], triple[31,44,52], is another example. All24
certificates retain raw panel/endpoint/index/block/gap information in result.json.

## Concrete reversible recipe

State consists of27cards with orientations mod3, positions0..26; position0
is unread. Input selects positioni>=1 and face offsetk0..2, emits that card's
current face+k, rotates it by+1, then swaps it with position0. Two auxiliary
inputs emit separate fixed symbols and leave the normal state unchanged.
The78normal readheads and2auxiliary inputs are distinct; this does not assert
the historical plaintext alphabet has80symbols. From a known state an output
uniquely identifies its head, so decryption is deterministic; all state updates
have explicit inverses. Three inputs at one card position share one update.

`cipher.py` supplies `encrypt(inputs, initial)`, `decrypt(outputs, initial)`,
`step` and `reverse_step`. State entries are(card identity,orientation).
Codes3*card+face and twoauxiliaries are NORMALIZED toy outputs, not a Noita
plaintext or recovered static key. This makes the proposed move executable.

The next normal output cannot be the same card, even across unchanged auxiliary
steps. N702checks that consequence after deleting the two frozen auxiliary
symbols[14,82]. All actual failures are immediate, so altering auxiliary
handling cannot fix these particular pairs. Changing the rotation amount or
the15free orientation bits ofN700 cannot fix card-identity repetitions either.

## Input and controls

Soleactualdata/corpus.json remains full1036symbols. We use within-panel body
positions[1:L), an explicit necessary-subset convention, not a known header
role. Positions are raw0-based/header-inclusive/half-open, no cross-panel joins.
The frozen partition was fitted to four hypothetical equal-input windows,
but this additional rejection uses adjacent ciphertext directly, not new
plaintext equalities. All data/key had been exposed; no blind prediction.

Producer exhausts85194length3input words across all2/3-card orders and
orientations,255582steps:encrypt/decrypt/state-inverse roundtrips and card
taboo all pass. It also checks211572one-step state-pair covariance cases;
this covariance under fixed updates extends to whole repeated words.
The exhaustive receipt binds this one finite universe, not independent samples.

16fresh27-card full-nine-panel sources all satisfy the taboo.16negatives
change an adjacent normal output to another face of the same card, preserving
the count of literal equal-CT neighbours; all are detected. Thus the test is
stronger than merely checking the observed absence of identical CT doubles.
No frequency significance, source language or unknown-partition recovery claim.

Independent audit uses explicit flat face-slot packets, rotating and exchanging
three-entry slices rather than producer card/orientation tuples. It regenerates
the complete85194case receipt, independently decodes and reverses every word,
checks full-state covariance for all211572cases, replays all16source histories,
mutations/taboos and all24actual raw certificates. Audit PASS. Producer0.425s,
standardlibrary only; no native search, hints or worker issue.

Related N173/N174scalar83-card pivot reductions and N635/N689pair readouts were
inspected. This test adds the three-faces-per-card equality consequence; it is
not a rerun of their homophonic language fitting or a claim pivot ideas are new.

- Result SHA-256: `9be698527638e35842f6e4d04b625d069d2372e0b3aaf68611e1002888b91af8`.
- Auditor SHA-256: `5e60daeb0003e5963ace4abaa2291d534c5637344993938a0ee0c94fee78c1a4`.
- Exhaustive mechanics receipt SHA-256:
  `d44d9683e0b943125dfe0a90e877a21383ea6e3a5179a9fc1b0b7c33e1e425bd`.
- Frozen prior partition/action key SHA-256:
  `19dba971662a49751dc8189a0657389316da18c55d9aadbf78d0206af4267f3a`.

Exact corpus/prior chart/plan/producer/cipher hashes are in result.json. Commands
run.py then audit.py, standard-library Python -B through uv. The constraint is
useful for a prospective joint chart/recipe test; rejecting one fitted chart
does not prove the entire recipe impossible. The puzzle remains unsolved.

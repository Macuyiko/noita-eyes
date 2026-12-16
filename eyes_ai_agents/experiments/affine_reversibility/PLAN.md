# N356: check reversibility before input-dependent affine search

Model: observed ciphertext value is the complete persistent state. Optionally
use fixed bijections I(previous) and O(next) onto F83. Each active input code j
updates O(next)=a_j*I(previous)+b_j mod83; a_j may be zero. Each code has a fixed
plaintext meaning, aliases allowed; all active codes are available at every
reached state. Require unambiguous plaintext recovery for arbitrary following
valid inputs, not merely encoding of one chosen trace. No extra hidden state,
state-dependent input availability, clock or future side channel.

Question: does varying a_j really enlarge the reversible multi-character family?
Claim to verify: two different slopes intersect at one state, forcing the
colliding codes to have the same meaning. With >=2slopes the collision graph
of active codes is connected, so every code must mean the same character.
Thus a nontrivial alphabet requires one shared slope. For I=O=id this is
N123's existing numeric coefficient family; for I=O=q it is a uniform-slope
unknown-order family; independent I/O remain a distinct mixed-alphabet case.
Do NOT infer any prior heuristic fit excludes these families or languages.

Corpus use: full sole1036cells; independently verify all83possible predecessor
labels already occur on670internal prefix edges with current raw[2:floor2n/3).
Store one exact source pair for each state. No same-plaintext/isomorph premise,
header interpretation, alphabet-size cap, fitting or held-out prediction. All
data preexposed. Reached-state coverage does not prove universal availability.

Before asserting theorem: exhaustive all ternary inactive/A/B assignments on
all affine operations over F2 and F3 (81+19683cases); compare direct next-output
ambiguity with the claimed condition. Verify every normalized nonparallel
intersection over F83 (82*83=6806) using algebra and forward state enumeration.
Eight fresh supplied-key full83state/83code readouts, a including0, input/output
bijections shared or independent, fixed37meaning aliases; exact55112transitions.
These are mechanics, not unknown-key recovery or natural-language evidence.
Counterexamples must show why state-dependent availability and extra hidden
state lie outside the result. Preserve those boundaries, not a blanket ban.

Controls: one global corpus relabeling, seed356201, transports every source
witness/state-coverage fact; exact invariance, not a negative/null/p-value.
No optimizer, adaptive model/source/key sweep, timeout, fitting budget or split.
Finite budget is exactly the enumerations and eight seed356001..008fixtures
above, plus one explicit availability and one hidden-state toy. Independent
checker uses output-bucket collision graphs rather than the producer decoder,
checks all assignment flags, roots, fixtures, boundaries, input/key/code hashes,
and source coordinate witnesses. Run verify.py and append a scoped ledger row.

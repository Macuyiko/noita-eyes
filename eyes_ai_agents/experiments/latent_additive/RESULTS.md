# N364 — latent additive feedback: no plaintext lead

The frozen one-register rule `z=current_ciphertext-previous_z (mod83)` passed
all eight recovery gates but yielded no coherent Eyes text. All72 complete
actual/control outputs (8252 characters) were read, including their frozen
suffixes. Occasional words/fragments are not cribs. The bounded numeric decoder
is parked; this is not a formal exclusion of the model or either language.

English37/Finnish40 alphabets include digits and space. h0 resets previous_z=0
and processes every raw cell; h1 treats raw[0] as the transmitted latent primer.
All1036 raw cells remain present. Prior-ciphertext feedback tests N07/N25/N123
are different models. The user's simple-machine suggestion motivates the test
but supplies neither a recipe nor evidence for numeric additive feedback.

| Language / framing | Fresh reserved recovery, of348 | Actual suffix score/char | Control |
|---|---:|---:|---:|
| EN / h0 |343,345| -4.840862 | -4.899518 |
| EN / h1 |342,347| -4.801628 | -4.921938 |
| FI / h0 |338,346| -4.397798 | -4.457503 |
| FI / h1 |321,347| -4.293230 | -4.414251 |

All16 fits /128 restarts /32million nominal proposals finished normally.
No timeout, gate failure, retry, post-evaluation model variant, or unmapped
suffix code occurred. All83 latent IDs were present in every target/control
training portion. Training-only selection froze each map before348 reserved
characters were scored. h0 training688, h1 training679. State carries through
the split. All target data and source prose were already exposed; this is
retrospective validation, not a previously unseen historical prediction.

Actual beats the single comparator in all four scores, but neither produces
coherent text. A score advantage is not a message or a p-value. The globally
shared nonlinear raw relabeling fixes0 and preserves every literal copy,
equality/isomorph pattern, histogram up to relabeling, length, and raw no-double
property. It changes the arithmetic structure, does not preserve every derived
nuisance, and cannot be absorbed by one stationary latent relabeling: each of83
source latent IDs maps to multiple control IDs in each framing. Scalar raw
multiplication would be a gauge, so it is explicitly avoided.

Plants use fresh fixed maps/carriers and two previously exposed source passages
at final20% offsets21000/24000. They enforce raw no-doubles through carrier
choice, not a purported universal decoder property. Minimum two aliases per
occurring character ensures availability; no forced all83 raw/code coverage,
key resampling, or replacement passage. For latent positions i>=2, adjacent
raw equality is equivalent to z_i=z_(i-2). This is a model identity, not an
established Eyes plaintext constraint.

The independent checker imports no producer/optimizer. It checks27671 exhaustive
small-field inverse/alternating-sum cases; reconstructs8288 fixture raw cells,
source offsets in explicit corpus order, key/carrier seeds and no-double choices;
rebuilds both complete dense language models with the pinned independent Counter
helper; and checks all128 restart maps, scalar scores, frozen training selection
within1e-6, complete outputs and suffix accuracy. It also checks numeric-scaling
gauge examples and control non-equivalence. It does not certify every annealing
proposal or global optimality.

Exact corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`9d463133ff99eed8d98ed135854b3230f29100e1b623585a15de7dffdcc61be2`.
All source/model/plan/producer/helper hashes and individual key hashes are in
result.json; the final checker and result hashes are in check.json. Coordinates
are raw zero-based, header-inclusive, half-open. No old workspace code was run.

Reopen only with independent new construction/representation evidence; do not
add arithmetic, reset, alphabet or ordering variants merely because these outputs
failed. No historical mechanism, key, plaintext, language or solution is claimed.

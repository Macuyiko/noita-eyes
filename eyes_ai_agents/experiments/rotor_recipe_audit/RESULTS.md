# Frozen slow-rotor recipes: decoding and planted-passage audit

This audits the exact N780 recipes and seeds without modifying their original
files, sampling new keys, changing cooldowns or fitting the target. All 1036
target symbols are retained for the observed reference. Coordinates are
zero-based, header-inclusive, half-open. Everything was previously exposed.
The plan, source helpers, source report and corpus are hash-pinned in result.json;
audit.json pins that result and the independent checker.

## Unique decoding

The 37-character random-inner and affine-inner variants pass independent
supplied-key inverse decoding of all 32,864 body symbols in their 32 source
cases. Their disjoint pools partition all 83 labels, allowing a receiver to
undo both rotors and identify the unique input class. No unknown key is
recovered. The independent checker also confirms exact deterministic emission
at every position. This does not assert backward-invertibility of the counter
or cache; decoding proceeds forward from a known initial state.

The 83-token recipe fails a necessary unique-decoding condition at **every one
of 16,432 visited pre-emission states** across its 16 cases. All 83 input tokens
are allowed, but the anti-repeat rule prohibits the previous output. There
are at most 82 available outputs: some two inputs must collide. For frozen
seed780000, E1 raw position1 after header54, tokens10 and55 both emit13.
An arbitrary-length one-output-per-token ciphertext ending there is ambiguous.
Future differences in trigger state do not repair this length-one continuation.

Thus this exact unrestricted 83-token recipe is not a uniquely decryptable
fixed-length stream encoder. Restricted input languages, extra outputs, a
larger output alphabet, or admissibility rules would be different models and
must be specified before being credited. This argument does not assume the
Eyes have an alphabet of26/37 or exclude all83-token mechanisms. Universal
no-repeat is a rule of these generators, not established for the true cipher.

## The two planted isomorphs must be measured jointly

A strong planted match here means a valid partial bijection, no fixed labels,
and R=L-D>=7 at H3 E4[68:102)~W4[71:105) or
H5 W1[29:57)~E2[34:62). Both planted input equalities are exact in the sources.
The observed corpus has both strong matches and E1/W1[37:50) agreement.

| Frozen variant | Cases | Anywhere maxR>=7 | Strong H3 | Strong H5 | Both |
|---|---:|---:|---:|---:|---:|
| 37 chars, random inner | 16 | 2 | 1 | 1 | 0 |
| 83 tokens, random inner | 16 | 2 | 2 | 0 | 0 |
| 37 chars, affine inner | 16 | 3 | 3 | 0 | 0 |

None of the 48 sampled keys reproduces both strong planted matches; consequently
none has those plus the exact13-cell agreement. The earlier anywhere maximum
was not a check of the claimed joint signature. The table does not constitute
a family exclusion or a probability estimate: source text, planted words and
key distribution are particular choices; target-informed recipe selection
already occurred. Individual matches establish only that a specified local
feature can occur.

## Checks and implications

run.py reproduces all 48 original encoder outputs exactly with the original
random draw order. check.py independently uses inverse rotor composition for
all outputs and decoding, all-input emission maps at every visited state,
the explicit collisions, pairwise equality tests for both anchor maps, all
summary counts, and 1113 exhaustive tiny no-repeat maps. All checks pass.
The raw position0 plaintext input was ignored by the original source generator
encoder and replaced by a random header; the supplied-key decoding statement
therefore covers body[1:) only. These are synthetic fixtures, never replacement
analysis corpora. They are not full-corpus Eyes fits.

This closes the claimed evidence for advancing these particular fingerprints
directly to a large key search. The disjoint-pool versions remain decryptable
candidate encoders, with no demonstrated unknown-key recovery or matching joint
target fit. A future test must use a substantively specified mechanism or new
identifying evidence; changing cooldown or slow-step thresholds after this
evaluation cannot be presented as success for the frozen recipes.

Commands: `uv.exe run --no-project python -B experiments/rotor_recipe_audit/run.py`
and the corresponding `check.py`. No solver, network access or old workspace
dependency was used. No new historical mechanism, plaintext or language claim.

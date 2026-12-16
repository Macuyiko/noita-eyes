# Trimmed equal-move hypotheses also fail for the common reserve clock

N236's entry-head test does not force context dependence: an L-cell isomorph
may instead represent an entry head and L-1 common moves. This follow-up uses
exactly that shifted interpretation, rather than reusing the failed L-move
premises or calling a changed model an N236 success.

The model here is specifically the N188 IV-swap/non-top-selector/swap-then-
common-arbitrary-reserve-permutation construction. No selector-count cap or
reserve cycle shape is imposed. The assumed equal move words are E2[40:71]
versus E2[75:106], E4[58:90] versus E5[59:91], and E4[69:102] versus W4[72:105].
Their identities are hypotheses, not plaintext observations.

For every one of83 initial top labels, the resulting96 token constraints
contradict a common reserve permutation. All83 cases have a connected constraint
component with more than one distinct token and closed-walk gcd1. Any permutation
cycle containing that component would have length dividing1, identifying those
distinct tokens. This exact certificate rules out that head; it is not a timeout
or failed heuristic recovery. The originally planned82-cycle-length check also
rejects all heads. The gcd1 observation is a stronger post-evaluation certificate,
not a changed model or new numerical score.

## Derivation

At full position p the emitted token x occupies R^(p-1)q(x), where q gives its
initial reserve position. Equal selectors at positions p and p+delta imply
x_B=H^delta(x_A), H=q^-1 R^-1 q. The three shifts are35,1,3. In each undirected
edge component, integer potentials represent walks in powers of H. Every closed
walk residual must be divisible by the actual cycle length. Distinct token
labels must have distinct potential residues. A gcd1 component with multiple
labels is therefore impossible. The test does not otherwise establish global
cycle packing; admissible components alone would have been UNKNOWN.

## Scope and checks

This excludes ONLY this construction together with these three trimmed common-
selector hypotheses and common reset/clock semantics. It does not exclude the
construction on the corpus without those word identities. It does not establish
different plaintext, state-dependent selection, or a particular alternative.
The observed ciphertext isomorphs and N234 comparison remain valid.

All32 new shape-matched physical plants pass with their true top/token permutation,
including every true component cycle length. The independent checker reconstructs
ownership using a literal unrotated deck, simulates physical plants via card->
position updates, and recomputes potentials with a different graph traversal.
It checks all actual/control edges, component gcd/length sets and current hashes.
256 additional small-degree exhaustive permutation oracles have no false
exclusions. These additional oracles ran during the post-target independent
audit, rather than before target as grouped in the plan; physical plants and
basic graph fixtures preceded target. This timing deviation changes no model,
parameters, result or exact certificate, and is not hidden as prospective gating.

Global affine renaming transports every head and result; this is invariance,
not a null, p-value, or independent support. No language fitting, native solver,
unknown-key recovery or shelved SAT job was run. All1036 corpus values retained;
positions zero-based/header-inclusive/half-open, body t=fullpos-1. All corpus
data previously exposed; this is a retrospective conditional premise check.
No plaintext, language, historical key or solution recovered.

Commands: uv.exe run --no-project python -B experiments/trimmed_move_clock/run.py
and uv.exe run --no-project python -B experiments/trimmed_move_clock/check.py.

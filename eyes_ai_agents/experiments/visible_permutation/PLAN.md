# N366 — necessary invertible-state check, not another key witness

Frozen before computing new model constraints. N365 made only input decoding
unique; it did not require each input to act bijectively on state. Test the
distinct model x=current raw symbol, next=P_a(x), with fixed permutations P_a
of83 states and unique input decoding at every visited state. Raw[0] is an IV;
all1036 raw cells retained,1027 transitions. No alphabet cap or language prior.
State is fully visible; this is NOT an ordinary hidden-deck realization.

Same four hypothesis sets and two input framings as N365: H1/H2/H3 separately
and jointly. H1 E2[39:71]~E2[74:106], H2 E4[57:90]~E5[58:91],
H3 E4[68:102]~W4[71:105]. Output framing equates inputs at all paired cells;
entry framing omits each first paired cell. PT/code identities are hypotheses.
Shared letters with state-dependent/random aliases need not share a chosen code.

Identical observed directed edges force the same code by unique decoding.
Union these identities with the declared ones. Reject only if one resulting
code class requires either two different outputs from one state (FUNCTION),
or two different predecessor states into one output (INVERSE). Each class
passing these tests is an extendible partial permutation, but this does NOT
prove joint completion with unique decoding, bounded alphabet, a group/deck
readout, meaningful PT or an actual key. No greedy coloring or completion fit.
Falsifier: short equality-chain plus the two conflicting observed transitions.

Budget:8 actual checks and16 globally shared raw-label permutations (seed366501+i)
of each. These preserve all relevant equality structure and must be invariant;
not statistical null samples/independent evidence. No new windows, state copies,
memory lengths, source cribs, alphabet choices, key search or timeout expansion.
All target data and N365 outcomes exposed. Only descriptive fixedpoint inspection
was done first: each primary window has no identical paired raw cells; this
inspection supplies no new input identity or fitting criterion.

Calibration before target: all97 pairs of one-input transitions over n2,n3
against exhaustive n! permutations (including forward and inverse conflicts);
eight fresh full-nine known reversible point-action fixtures,37 inputs. Use
P_a(x)=L^-1(R(x)+a mod83), with independent random83-permutations L,R, a0..36.
These actions are permutations and all input outputs are distinct at each x;
they need not commute. Assign arbitrary input codes to the declared joint
output-identity components and encode with random IVs. No source language,
adjacent-duplicate/coverage filtering, key resampling or recovery claim.

Independent check imports no producer: rebuild code components using graph
traversal, replay all certificate chains and both conflict types, verify every
class's partial-map injectivity in unexcluded cases, regenerate all fixture
keys/inputs/IVs and physically decode, repeat all128 renamed decisions. Record
hashes and coordinate conversion, append ledger, update only ledger SHA, verify.py.
N365 was progress (audited structural boundary); compatible cases here do NOT
authorize fitting another arbitrary table or promote the model toward a solution.

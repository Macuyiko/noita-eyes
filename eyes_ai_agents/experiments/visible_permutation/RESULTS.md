# N366 — invertible-state condition adds no rejection here

The three entry-adjusted repeated-input hypotheses remain unexcluded by the
necessary partial-permutation test. Requiring each input to act invertibly on
the visible83-state machine adds **no new contradiction** beyond N365. This
does not establish full compatibility, a small input alphabet, meaningful text,
or a deck/group cipher. No new arbitrary key was fitted or completed.

Model: raw[0] is a transmitted IV; each subsequent output is P_a(previousraw),
with fixed83-state permutations P_a and unique decoding of a at each state.
Shared chosen-input identities are hypotheses, not ciphertext observations or
necessarily shared letters under homophonic/state-dependent choice.

| Hypothesis set | Output framing | Entry framing |
|---|---|---|
| H1 E2[39:71]~E2[74:106] | No partial contradiction | No partial contradiction |
| H2 E4[57:90]~E5[58:91] | No partial contradiction | No partial contradiction |
| H3 E4[68:102]~W4[71:105] | Existing FUNCTION conflict | No partial contradiction |
| All three | Existing FUNCTION conflict | No partial contradiction |

Output framing includes each first paired input; entry framing omits it. The
existing conflict is E4[67:69]=[26,79] vs W4[70:72]=[26,63], requiring one
chosen input from state26 to emit two different outputs. This is the same N365
certificate, not independent new evidence. No inverse-state conflict is forced
in an otherwise unexcluded case. Each resulting code class is individually an
extendible partial permutation; jointly completing all classes with unique input
decoding, merging to a small alphabet and identifying language remain untested.
The754 forced equivalence classes in the joint entry case are NOT an input
alphabet lower bound: different classes may be assigned the same input.

The N36519-input constructed lookup witness itself fails state invertibility,
already on observed transitions: artificial input1 sends E1's predecessor50
at raw[1] to66, and predecessor70 at raw[12] to66. One permutation cannot do
both. All19 completed maps are nonpermutations;200 observed (code,output)
classes contain at least two distinct predecessor states. These counts audit
that particular artificial coloring/key, not all recolorings or the alignment
hypotheses. The prior report already explicitly excluded a group/deck claim;
this supplies an inspectable reason for that boundary.

The test unions declared identities and identical observed directed edges
(unique input decoding), then checks both function and inverse-function
consistency. No language resource, crib, alphabet cap, optimizer, native solver,
or unseen target was used. All1036 raw cells remain present:9 IVs and1027
transitions. Coordinates raw zero-based/header-inclusive/half-open; certificate
indices concatenate panels in explicit corpus order. All data were exposed.

Before target checks, all97 pairs of same-input transitions over n2/n3 agree
with exhaustive permutation oracles. Eight fresh37-input fully reversible
known-machine fixtures use independent L,R and P_a(x)=L^-1(R(x)+a mod83),
without raw no-double/coverage conditioning or key resampling. The independent
checker verifies every action's bijectivity and unique input decoding, all8288
fixture raw cells, known input identities and key/IV seeds, all8 target cases,
and128 globally renamed cases. Renamings are invariant tests, not null samples
or independent confirmations. A checker-only fixture panel-order error was
preserved/corrected; see AUDIT_NOTE.md. Producer/results/seeds were not changed
or rerun. Producer and corrected checker exited0; checker PASS.

Exact corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`3723f89418a90dd618a6d473f7a0227118107e3eb1d7719b8245e14aba0469a8`.
Source/key/plan/producer hashes are in result.json; checker and previous-witness
hashes in check.json. No historical key, mechanism, plaintext, language or
solution is identified. This low-yield consistency filter is now closed; it
does not authorize another arbitrary permutation completion or alphabet sweep.

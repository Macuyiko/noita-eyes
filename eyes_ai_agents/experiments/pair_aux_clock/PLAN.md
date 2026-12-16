# Pair-step clock on the five-output auxiliary wheel

Separate model from N640: pair steps now advance auxiliary phase by a
constant lambda mod5, enumerating all five rates0..4. Auxiliary steps
advance by one of at most two distinct nonzero steps S and then emit the
phase label. Pair/card branch otherwise arbitrary within N635's two-head
pivot construction. Auxiliary steps leave cards unchanged. This is a
registered coupling test, not a revision of N640's excluded model.

Between consecutive auxiliary outputs at raw i<j, phase difference is
lambda*(j-i-1)+s mod5 for some s in S. All24 wheel charts (smallest label
phase0), all10 nonempty step sets of size<=2, and all5 rates are allowed.
Initial phases arbitrary per panel. The four corrected trimmed input-word
hypotheses restrict auxiliary classes to1573 invariant five-sets and
require each observed auxiliary relative map to be a constant wheel shift.
Raw payload offsets0/1/2 tested separately. All1036 cells retained; all
target data previously exposed; zero-based/header-inclusive/half-open.

Falsifier: no auxiliary chart/step/rate survives. A survivor is necessary
auxiliary compatibility only, not a pair chart/history/key/plaintext.
Budget complete1573*24*10*5 cases per framing, early exact rejection
allowed; no native solver or heuristic and no post-evaluation expansion.

Four fresh physical controls641000..3: target lengths, random pair/wheel
chart, independent panel starts/phases, two nonzero auxiliary steps,
nonzero random clock rate1..4. Uniform37-input words over35 pair heads
and2 auxiliary inputs copied at the four corrected windows. Same full
enumeration budget; generating normalized chart/rate/steps must survive.
Save exact corpus/source/input/key/code hashes. No predictive reserve.

Independent audit: raw auxiliary event pairs and gap residues, independent
class enumeration, successor-permutation powers rather than subtraction
in a phase chart; regenerate physical sources with identity-to-position
updates. Exhaust all auxiliary/pair category words through length6 for
all rates, allowed auxiliary-step sets and initial phases, checking
decoding, inversion, no-doubles where output, and isomorphism.

Important possible short certificate: an auxiliary-only repeat separated
by a raw distance congruent1 mod5 forces s=0 for any lambda. This rejects
that auxiliary class without choosing a chart, rate, or step budget.
Record such witnesses if present, but do not assume all classes have them.
No statistical significance from candidate counts or reused equalities.

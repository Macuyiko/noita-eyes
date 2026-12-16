# Pair-only subsequence necessary condition for either pivot orientation

Model:13 distinct cards, arbitrary shared78-pair eye chart,5 separate
auxiliary eyes. An input selects any two nonpivot positions i,j, emits
their unordered identities, and applies either three-cycle through the
pivot. The allowed input alphabet is unrestricted up to all head pairs;
even permitting the orientation to vary by input does not weaken the
necessary condition. Auxiliary steps may evolve their own state but do
not change cards. Initial states may differ across panels.

One emitted card enters the pivot and remains there through any following
auxiliary steps. Thus the next pair output cannot equal the previous
pair output. This is a structural consequence, not a universal-no-doubles
assumption on the auxiliary branch. It applies to both varying read heads,
unlike N637's degree bound and N638's lag-two condition.

Use four corrected trimmed input-word hypotheses as N638-N641, allowing
all1573 invariant auxiliary5classes, not just static auxiliaries. For
each class delete its symbols and test pair subsequences after raw payload
offsets0/1/2. Falsifier: a consecutive equal pair symbol in every class.
If some classes survive, report remaining choices only; no chart/history
or compatibility claim. Save raw equality/gap witnesses for rejections.

Budget complete enumeration, no native solver/optimization/prediction.
All1036 target symbols retained, already exposed; raw zero-based/header-
inclusive/half-open. Auxiliary membership depends on the four repeated-
word hypotheses. No language, input alphabet cap, common reset or numeric
chart. Card-changing auxiliary steps and other pair updates remain open.

Checks: reuse the four exposed N638 inverse-orientation physical sources
and four exposed N641 forward-orientation/clock sources, same enumeration;
true auxiliary class must survive. These are already-audited reused traces,
not fresh blind controls or statistical replications. Independently replay
all raw-gap certificates and all candidate-class decisions. Exhaust all
two-pair-input words for card counts3..13 in both orientations using a
separate identity-to-position implementation.

Relevant prior evidence N635 established the no-repeat property on
physical prototypes but did not test deletion of every possible auxiliary
class; N637/N638 cover narrower fixed-common-position transition geometry.
N640/N641 concern auxiliary behavior, not this pair-only subsequence.

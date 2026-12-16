# Review of the resynchronization and rotor proposal

The attached analysis supplies useful observations, but its broad family
exclusions do not follow. This review adds an explicit counterexample and
independently checks the strongest algebraic certificate. No Noita key is fitted.
All corpus coordinates are zero-based, header-inclusive, half-open. All 1036
symbols are retained; result.json pins the corpus, code, key and reviewed reports.
The corpus was previously exposed throughout; no untouched evaluation set exists.

## Literal re-agreement does not establish state resynchronization

counterexample_key.json gives three fixed-position permutations on 83 cards.
Each permutation is a full 83-cycle, moves every position, and has a distinct
nonzero head. Apply a permutation, then emit the top card. Distinct heads allow
unique decoding from a known deck; nonzero heads guarantee no adjacent repeat.
Each update is invertible.

Starting from the identity deck, encrypt A followed by thirteen Cs, and B
followed by thirteen Cs. The first outputs differ (1 versus 3); the following
thirteen outputs agree exactly (6,11,...,66). Yet the decks differ in three
positions after every step. There are no homophones, resets or state convergence.
The independent checker uses inverse card-position updates, decodes both words,
reverses them, and verifies the fourteen unequal state pairs.

This is a deliberately constructed logical counterexample, not a probability
estimate or a proposed Noita key. It refutes the claimed impossibility even when
each update moves the whole deck. Whether such agreement is likely under a
particular restricted generator distribution is a separate question.

## A useful exact conditional exclusion

Let A be the observed map E4[68:102) -> W4[71:105), and B the map
W1[29:57) -> E2[34:62). Observed edges force:

    A(B^-1(63)) = A(13) = 60
    B^-1(A(63)) = B^-1(31) = 49

Thus these partial maps cannot have commuting permutation completions. If both
passages are equal input words and their output maps must be powers of one
common fixed permutation, that model is impossible. Arbitrary constant initial
clock phases do not repair it: the resulting maps would still commute. The
certificate does not establish either equal-input premise, nor exclude general
decks, arbitrary periodic tables or different panel output charts.

## No periodic IC peak is not a family exclusion

The period-137 per-panel statistic has zero eligible within-column pairs;
period 136 has one. Counts at periods 83 and 105 are respectively 289 and 102
with first cells included. A high-period non-detection therefore cannot exclude
all periodic substitutions. Lower-period non-detection is also conditional on
plaintext statistics, emission rules and test power. The supplied calibrations
validate particular synthetic sources, not every source in the family.

Likewise, 0/16 simulated successes does not prove impossibility. Balanced small
homophone pools and specified LRU rules are particular recipes; flat IC does
not exclude general static homophony. Frequency-proportional pool sizes can
flatten output frequencies. Whether a full mechanism meets the joint corpus
constraints remains unestablished.

The aligned post-divergence agreements are useful structure. The matched controls
support their non-automatic placement under that null; they do not measure hidden
state convergence. A homophone-choice cache is itself state and must be included
when claiming two states coincide. Fingerprint matches for slow two-rotor models
are compatibility evidence only. Freeze one complete reversible recipe before
testing its joint predictions; do not tune cooldown or stepping after evaluation.

run.py and check.py both pass. audit.json pins the independently checked result
and checker. The original N770-N780 artifacts are unchanged; their broad
interpretations should be read with the limits above.

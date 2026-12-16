# Eliminate the choice of trigger *and* letter layout statistically

New question suggested by the completed 16-rule classifier: can the
ordinary rotation be identified at the actual corpus size when both the
exceptional action and the letter/space-to-slot map are random and unknown?
Under a d-cell stretch of ordinary advances two outputs can be equal only
if their heads differ by -ds modulo 83. Marginalizing over head layouts
does not remove the size of the overlap of the available intervals. Unlike
the fixed-order N1049 lag pilot, this estimates across omitted glyph slots,
space locations and unspecified trigger maps and calibrates class recovery.

Freeze classes (width, unsigned stride): width 27 and magnitudes 27..41;
width 37 and magnitudes 37..41. Pool the two directions. Read 27 distinct
heads sampled without replacement from the width, first for space then
letters. Each draw takes a fresh uniformly shuffled trigger action with
the inverse destination of its space slot outside the window. At every
other character rotate by the selected stride. Reset before each body;
initial deck arbitrary. These models exclude the exceptional one-sided
boundary stride and assume contiguous support *available*, not necessarily
all used in each passage. Backgrounds: a random fixed normal permutation
mapping all window slots outside the window, and a distinct such normal
permutation per nonspace character. Each has the same corpus/register,
universal no doubles, unknown head chart and space trigger. Mix widths.

Use only marginal nearest-return frequencies up to lag 24, frozen from
the earlier ablation rather than hindsight on new control results. Pool
24 independent key/prose draws per class (balanced signs); each training
draw encrypts 20,000 consecutive Holmes characters. Add-1 smoothing over
the 25 bins. Fresh Grimm plants: 16 per class and 64 per background, each
with nine panel lengths and N1178 shared openings plus two body characters
common across the groups. Random keys and passage offsets are fresh for
each fixture. No true class info reaches scorer. Score suffixes starting
body index 26. Train seven, reserve W4/E5 without reranking.

Report exact class, unsigned-stride and width accuracy, confusion by
width, plus strongest false positives. Class acceptance: training gap >=3
nats over second class and both backgrounds, reserve winner beats both
backgrounds. Allow target screening only for >=50% exact class accuracy
overall (chance 1/20), >=6/16 in every class, and <=6 strong false accepts
of 128. Do not retrofit magnitude-only gating. As a predeclared fallback
for poor fine discrimination, separately test the weaker *clock versus
backgrounds* question using a single 20-class equal prior log mixture
per dataset versus the equal two-background mixture. Positive if the
training log ratio >=3 and reserve log ratio >0. Only score the Eyes on
this family question if >=65% of 320 plants test positive AND <=6/128
background plants do. If either gate passes use identical 32 N770 controls
and same split, with no new optimizer. Neither test is a physical key
or blanket exclusion. Budget 120 s native; no expansions. Independently
check sampled C++ profiles and per-panel likelihoods against explicit
physical decks and Python counts.

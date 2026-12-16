# Assignment-cycle and block-order recovery: fresh-key gate failed

The new recovery pipeline does not recover the fresh known key. Affine-
normalized matches are5/83and3/83in the two equivalent views, including the
two normalization anchors. Random-start single swaps give2/83in each view.
Both new-arm cases fail the exact-key gate. No actual Eyes, character-map,
plaintext-language or source-selection fit was performed; no cipher exclusion.

This is a new algorithm within N36/N327's unchanged feedback hypothesis:
q(current)-q(previous)=s(input)mod83, arbitrary q, distinct nonzero increments,
visible initial state raw0. It does not inherit their failures as family
exclusions or assume the raw isomorph windows contain identical plaintext.
One fresh English37 source/key has all83visible labels in its prefix and25
actually occurring plaintext increments; neither coverage nor source was
filtered or resampled. A global relabeling gives a second equivalent view,
not a second independent key/text or statistical replication.

The new initializer maximizes observed transition weight as a derangement
assignment, then merges cycles by swapping successor arcs at minimum weight
loss. Following the resulting83cycle proposes a circular alphabet. Optimality
is only for the assignment, not the patched Hamiltonian cycle. One initial
order is refined8times; it is not8independent initialization discoveries.

Refinement moves whole contiguous order blocks (three-cut rotation), reverses
intervals, or swaps positions. It preserves label0atorderposition0. Comparison
uses8fresh random starts with unchanged N36single-coordinate swaps/gauge0/1.
Both use the same objective sum_d n_d*log(n_d), temperature10to.05and8x250000
proposals. This compares pipelines with two changed components, not a causal
ablation separating initialization from neighborhood. Equal proposal counts
do not imply equal runtime/work.

|View/pipeline|Selected objective|True-key objective|Canonical q matches|
|---|---:|---:|---:|
|Original/cycle+blocks|1889.532|2529.830|5/83|
|Original/random+swaps|1847.820|2529.830|2/83|
|Renamed/cycle+blocks|1882.466|2529.830|3/83|
|Renamed/random+swaps|1855.169|2529.830|2/83|

The small objective advantage is not recovery. True keys score far higher;
this does not prove global optimality or uniqueness of truth. New-arm time
is6.449/6.224seconds, comparator0.976/0.527seconds in recorded arm timers,
including schedules; not an isolated kernel benchmark. All32restarts and
8million nominal proposals complete, no guard/timeout/extra budget. Both arms
and both views are frozen before true-key comparisons.

Preliminary mechanical checks verify20tiny assignment problems by exhaustive
derangements and ideal dominant-transition matrices at n5/7/83. Sixty-four
short block-kernel runs retain every proposal, acceptance and state. The
independent checker replays all6400short proposals, including precise current/
best selection, and checks source/key/wheel generation, all patch choices,
weighted-vs-direct Counter scores, all32best/final keys and scores, selected
restarts and regenerated schedule hashes. The unchanged N36kernel is shared
and hash-pinned; full8million trajectories are not independently replayed.

Protocol timing deviation: the PLAN intended independent short-run replay
BEFORE fitting. The producer generated/retained those traces before fitting,
but the independent replay was actually performed AFTER all fits. It passes
without a code or output change. This is not retroactive prospective compliance
or repair of the failed recovery gate; no target fit or exclusion depends on it.

All1036sole corpus cells loaded/hash-checked for nine shapes only, unchanged.
Modeled synthetic bodies1027;679prefix transitions currentraw[1:floor(2*n/3)],
348reserve carries predecessor state. No blind target holdout; actual data and
English resource were already exposed. Coordinates raw0based/header-inclusive/
half-open; circular order positions separately named. Known-source full replay
validates the supplied generator key, not recovery by either algorithm.

Independent audit PASS, exact hashes in result.json/check.json. Result SHA256
f1c2aa2a2b34adf21d8166f14a71c5f324cabd3db03e2a3baf67dd9c2b51aac7.
Runtime uses numpy2.3.5/numba0.62.1/scipy1.16.3. Recheck:

    uv run --no-project --with numpy==2.3.5 python -X utf8 -B experiments/autokey_cycle_blocks/check.py

Decision: stop this pipeline without actual/character fitting. Do not add
assignment perturbations, more starts, move mixtures or budget after failure.
Unknown-order feedback and languages remain unexcluded; no key, meaningful
plaintext or complete solution. The overall puzzle remains unsolved.

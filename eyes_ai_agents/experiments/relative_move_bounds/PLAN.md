# Small changes between relative deck orders

Model two aligned ciphertext traces as emissions from one fixed
read slot on each of two decks. Each update applies a fixed
position permutation selected by the input. An identical update
leaves the relative permutation of output labels unchanged.
If updates differ by at most s moved positions, the relative
label permutation changes in at most s places. The target
observation is the ordered pair emitted at each raw index.
Assume no plaintext ties, common reset deck or language.

For both raw reset frames and all 36 aligned panel pairs, compute
the strongest interval-packing lower bound using this test:
an interval needs no change if its pairings form one partial
bijection. If it needs a change, try every single cut. A cut
is possible only if its two partial bijections can be extended
to permutations at Hamming distance at most s. If no cut
can do this, charge at least two changes for the interval.
Report s in {2,3,4,8,83}. Add a separate per-label switch count
bound, using disjoint successive observations of each label
and charging the larger total on either side. Independently
derive exact minimum extension distance on small permutations.

Evaluate the full nine-panel corpus and align overlapping
indices only, reporting unpaired tails. All target cells were
already exposed. Before target evaluation, compare extension
distances with all 4- and 5-card completions. Construct small
physically emitted traces with known moves, including cases in
which one bounded move works and where it cannot. Raw outputs
and relabelled copies must agree. This is a finite deterministic
bound, with no significance claim or recovery gate for a solver.

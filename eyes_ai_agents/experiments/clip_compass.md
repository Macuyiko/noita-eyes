# Five compass turns require four or more relative card positions

All nine raw[1,end) sequences from data/corpus.json, zero based header
inclusive. The header may start anywhere. All data were already exposed.
No input alphabet, plaintext equalities or deterministic turn rule are
needed. The test only uses the representation

    rank[output_i] = origin_i + p_i    modulo 83

where rank is one common permutation, p_i belongs to one fixed set of up
to three positions after body reads, and each turn between body reads
is drawn from {c, c+a, c-a, c+b, c-b}. Starting origins may differ.
The positions are measured relative to the origin after each turn.
In particular, one paperclip does not imply only one such position.
The result places no limit on how many positions a real author used.

## Coverage

A smaller triple can be padded to three. Translating and rescaling any
triple of distinct coordinates gives one of the 14 shapes enumerated in
clip_path.md. Rescaling preserves the form of the five turns. The center
is the mean modulo 83. For each of 83 centers, choose two of the 41
distinct nonzero opposite pairs. All 68060 resulting sets are distinct.
Degenerate choices are covered by padding. The same 14 shapes and 68060
sets give 952840 tests in total.

Each test uses the N2139 neighbor, lag-two and consecutive triple filters
and exhaustive circle placement. The arithmetic progressions (3403 sets
per shape) are checked first. Of 47642 cases, 1534 hit 3000 nodes, 171
hit 60000 and four hit 1500000. All four resolved under 30000000.
Of 840541 remaining irregular-shape cases, 5326 hit 20000 nodes and 208
hit 500000 nodes. All resolved under 10000000. The 64657 remaining sets
for the regular shape were checked separately with no caps. No fits.
There is no independently checked UNSAT certificate.

## Original 0, +/-1, +/-16 proposal

After normalizing a triple, the steps are 0, +/-u and +/-16u for some
nonzero u. Negating u gives the same set. A separate Python search
checks all 14 times 41 possibilities without using triples of consecutive
outputs. Because the turn set is symmetric around zero, it suffices to
use undirected adjacency and lag-two graphs. For P the normalized triple,
neighbor ranks must differ by elements of S+P-P excluding zero. Pairs
at lag two must differ by elements of S+S+P-P. For each proposed
separation of two labels, their shared and total observed neighbors
must fit into the intersection and union of the translated neighbor
sets. Assign each label a distinct rank by branching on the smallest
remaining domain. All cases exhaust within 19712 search nodes.

## Reproduction

Build clip_path.c as described in clip_path.md. From the repository root
run the following, which regenerates the final four arithmetic retries
inside the audit.

    foreach ($n in 'five_steps','five_steps_retry','compass','compass_rest','compass_direct','compass_check') {
        uv.exe run --no-project python -B "experiments/clip_$n.py"
    }

The audit checks set counts, center symmetries, the lists of capped cases,
and final statuses. Each of 28 planted simulations uses all five original
turns on physical paperclip decks, at the actual nine panel lengths. All
28 known placements passed the native filter, and the blind native search
found a compatible embedding for each. This tests solver acceptance,
not uniqueness or plaintext recovery. See clip_compass_check.json for
hashes and the generator seed. Nonsymmetric five-turn sets remain open
for irregular triples. Four or more positions remain open even for the
original compass rule.

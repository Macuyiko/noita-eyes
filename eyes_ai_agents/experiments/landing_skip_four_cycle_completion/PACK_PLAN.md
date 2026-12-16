# Complete the observed edges into cycles

Use the fixed mode patterns and full 93 ties from the
fourth-label experiment. Start with its archived joint
choices, then close every remaining open edge or path.
Only add four-cycles at this stage, retaining any short
cycles already forced by the trace. At each step choose a
longest open path, then try candidate cycles that cost
few additional directed edges and reuse already required
opposite pairs. Preserve full same-code closure, consistent
global first and second landings, and each cycle's direction.
Archive every move for independent verification.

For each attempt use a deterministic seed ranked by
970000+attempt and a sample of up to 128 viable cycles per
step. Test at most eight attempts and up to 30 seconds per
case. Stop after the first complete packing. Start with the
two controls and require at least one complete recovery of
the observed cycles before attempting the two Eyes patterns.
The known full plant codebooks are checked under the same
model. The greedy stage adds only four-cycles, so it may
fail on a completable planted case with a remaining two-cycle.

Success assigns every observed emission to a closed cycle
and proves a mutually consistent partial collection of input
maps. Each code is still defined on only some labels and
unrelated code groups may merge. Check observations and
global unambiguity wherever the partial maps are defined.
Neither success nor failure determines full book feasibility.
Both actual mode patterns and all source data are exposed.

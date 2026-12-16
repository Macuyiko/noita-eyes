# Search the trigger map with the starting deck profiled out

Use the two full physical N1167 controls tested in N1175. Fix the supplied
normal stride, width, landing and generating trigger flags on seven panels
E1 through E4 in engine order, excluding W4 and E5. The 795 training body
cells alone determine candidate domains and scores. Both permutations are
unknown. Keep W4 and E5 untouched by fit selection. A frozen key must
predict their 232 generating heads to count as recovery. The scopes are
previously exposed synthetic fixtures, with privileged training flags.
No real schedule is supplied or tested in this experiment.

For a candidate positional trigger map, propagate root-slot indices forward
along the fixed flag schedule. Count a unit credit for each allowed root
slot on an ordinary read and four credits for the unique root slot on a
trigger. The score is the sum of each label's unavoidable loss plus a
maximum-matching deficiency on its best slots. This lower bounds the
minimum weighted slot assignment cost and is exact at zero. At zero, obtain
one full starting deck from a perfect matching. For reported endpoints also
solve the exact weighted assignment independently. Every reported key must
replay the train and holdout physically. A zero on training is only a fit.

Use the sound root/map domains from fixed-schedule transport computed on
training only. Search the map by swapping two outputs or cycling three,
keeping its slot domains and bijectivity. Freeze eight starts per control:
four randomized perfect matchings and four privileged perturbations of
the true map by 4, 8, 12 and 16 legal disjoint swaps. Use 60,000 proposals
per start, seed 117600 plus case/start indices, 12 Numba threads, and
geometric cooling from 6 to 0.25. Keep the strict best score and stop each
start at zero or its cap. The privileged cases measure the local basin.
No rerating or tuning on the reserve. Score endpoints with an independent
literal deck and assignment implementation, and exhaust small keys to
check the lower bound, zero equivalence and replay. Report failures as
search limits, not proof of no key or uniqueness.

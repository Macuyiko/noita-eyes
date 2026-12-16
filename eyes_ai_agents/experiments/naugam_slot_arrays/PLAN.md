# N668: symbolic slot-memory recovery

Same conditional physical cipher as N665--667: 83 distinct cards, common
arbitrary initial deck, input h in 0..40 reads h, swaps h with h+33, rotates
right 8. Raw index0 is external; retained t equals raw t+1. Three primary
trimmed input-word hypotheses only (entry output/input remains untied).
This experiment changes the exact representation, not those assumptions.

Use Z3 5.4.1 QF_ABV, threads=16, random_seed=668. Each distinct ciphertext
prefix has one array mapping co-rotating slots to cards. Each transition
asserts the observed read and performs two Store operations; the initial83
slots are a permutation. Indices use widened unsigned modular arithmetic.
Merge head variables required equal by the three words, and assert different
heads for different next outputs at a common prefix. No source hints or
per-card histories; no parameter search. First model only.

Before substantial search, 12 tiny exhaustive-key oracles on 5/7 cards must
agree with native SAT/UNSAT and literal physical replay. Include copied-word
positives and impossible repeated-output negatives. A separately implemented
literal decoder validates every returned key. Pinning a known assignment is
an encoding check only, never recovery.

Fresh source seed668000: direct random/greedy head coloring of the target's
full prefix topology and copied-word classes, as N666/667, no resampling or
coverage repair. Require all83 eyes overall, >=82 eyes and41 heads in training.
Source receives the same fitting budget/configuration as target: 600 nominal
total seconds including build. Native timeout is a limit request; report real
elapsed time. No competing heavy jobs during fitting. UNKNOWN stops target.

Training panels global0,1,2,6,7,8 (667 retained cells); reserve3,4,5 (360).
Freeze first source key and a training-only injective head-name alignment;
require exact physical decoding and all360 reserved heads before actual fit.
No alignment repair or key enumeration. All target/topology, including reserve,
was previously exposed: retrospective prediction only, not pristine holdout.
Same fitting and selection budget on source and actual. A source failure
rejects this inference method for current use; it does not exclude the cipher.
SAT proves compatibility only. Native UNSAT needs independent certification
before any exclusion claim. Log corpus, source/input/key, code, plan, model
hashes and coordinates. Independent audit checks source generation/physics,
tiny oracles and any returned key/alignment. No old executable dependency.

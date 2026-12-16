# Numeric headers as Naugam deck cuts

The nine bodies exclude the following construction for every nonzero header multiplier. Interpret raw cell 0 as a number, rotate one unknown starting deck by an affine function of that number, then read the body from raw cell 1. Use a common contiguous read window, a common fixed-distance swap and a common rotation. Require the mechanism to prevent doubles for every input sequence. No plaintext alignment is imposed.

## Parameter reduction

Write the panel cut as `a * header + b (mod 83)`. A rotation of the unknown root absorbs `b`. After a read at slot `h`, the emitted card moves to `h + D + S`. A contiguous window of size K is disjoint from its translate exactly when K is at most the shorter cyclic distance g from 0 to D+S. Reflection changes the signs of D, S and a and preserves the family. Take `D+S = g` with g from 1 through 41. Increasing K to g only relaxes the read constraints. A zero guard displacement cannot prevent doubles on a nonempty alphabet.

All nine first body eyes are 66. Across the nine copies of the same starting card, one common slot must therefore lie inside all nine translated windows. Scanning 82 multipliers at every width leaves only +25 and −25, both requiring K of at least 34. This step uses the observed numeric headers and the common first body eye. It is independent of every later swap.

## Full-corpus and physical tests

For g from 34 through 41 and D from 1 through 82, the two nonzero multipliers leave 1,312 cases. Track each eye on every branch of the ciphertext prefix tree. Equal ciphertext prefixes from differently cut decks make the same swaps on the underlying circle. Intersect their readable windows and require the 83 distinct root labels to occupy distinct slots. The first 24 body cells exclude 1,223 cases and the remaining corpus excludes nine more. A separately implemented calculation in co-rotating positions reproduced every one of these classifications.

For the remaining 80, exact physical swaps on raw [1,25) combined with individual-card constraints on the rest of each body gave 74 UNSAT results. Four timeouts had S=0. In those cases every readable slot swaps with its own separate, permanently unread partner slot. In W3 raw [76,83), the sequence 37,0,37,5,38,55,37 requires 37 to alternate with a partner present in two disjoint sets.

The last rotating settings were (D,S,a) = (30,11,25) and (52,72,58), both at K=41. Joint two-card root tables and exact opening swaps gave UNSAT in each of five and four starting-slot branches, respectively. The SAT conclusions use solver results. No independently checked LRAT proof for this new family is included. Two planted controls passed the full-input checks, and 24 further fixed-root positive and negative controls checked the prefix encoder with a second SAT solver.

The degenerate D=0 case is pure rotation. At E3 raw 20 and 102 the same eye 47 appears 82 steps apart. Its positions differ by −S modulo 83, which violates the universal guard for any read set. S=0 gives no displacement and cannot prevent doubles.

At exactly 41 readable slots the exclusion also covers an arbitrary fixed read set. In the cycle whose step is D+S, a guarded set of 41 has forty gaps of length two and one gap of length three. It is a 41-term arithmetic progression. An invertible affine change of slot coordinates makes it contiguous while preserving fixed swaps, rotations, and affine cuts.

## Scope and evidence

The zero multiplier gives an identical start in every panel. The separate N1010 checked proof covers D33/S8/K41 for that case. Smaller noncontiguous read sets, other reset rules, unguarded inputs, other uses of the header and other ciphers remain open. The two-panel N1964 witness continues to replay both complete bodies.

The experiment results are in [the parameter census](naugam_all_guarded_header_cuts.json), [the 80 prefix cases](naugam_guarded_header_prefix.json), [the last rotating cases](naugam_guarded_header_finalists.json) and [the independent audit](naugam_guarded_header_audit.json). For D33/S8 alone, [the shortened four-label contradiction](naugam_header_core_span.json) records the W1, E2 and W3 prefixes sufficient to reject +25.

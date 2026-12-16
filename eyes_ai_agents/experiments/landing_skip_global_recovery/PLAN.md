# Global fixed-book ring recovery

Use N943's full planted traces at the two extremes of antipodal
codebook count. Reveal each book and the ranks of labels 17 and 36
at positions 0 and 1. Hide every other generating rank. Optimize
the exact number of invalid physical emissions on the remaining
unknown permutation, using all 1,009 emitted cells. Stop at zero
or the frozen proposal cap. Check a zero with a complete forward
and inverse replay, and measure planted rank agreement separately.
No assumed 93 ties or language scoring.

Use 16 parallel-tempering replicas, temperatures
0.5 * 64^(i/15), 8,192 proposals per replica and up to 128
rounds per case (16,777,216 proposals). Alternate neighboring
exchange pairs. Use 90% uniform swaps of two unanchored slots and
10% three-cycles of three distinct unanchored slots. Seed starts,
native proposals and exchanges from 944000, 944100+i and 944200,
respectively, plus a per-case offset of 10000. Use a 180-second
between-round guard. Use the same budget on both plants.

If either unhinted case fails to find a physical witness, run
one exposed diagnostic per plant with the same budget and starts
created by 12 disjoint swaps of the generating ring. This measures
recovery from those perturbations only. No actual ciphertext fit
in this capability test. Load the complete actual corpus to
verify the control shape and common openings. Do not retune.

Preflight physical scoring against a literal codec on 128 random
rings per plant and both generating keys. Verify each saved
native endpoint, frozen proposals, exchange decisions and selected
witnesses independently. Record input, model, build, key and log
hashes. All data are exposed. Coordinates zero-based,
header-inclusive and half-open.

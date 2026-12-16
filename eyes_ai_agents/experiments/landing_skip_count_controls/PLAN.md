# Calibrate the seven-skip threshold on synthetic tied traces

Use the N942 skip-on-landing codec, the full 1,036-cell Eyes shape
and actual first three symbols of each panel. Use all N933 ties.
In this codec zero input is equivalent to a return to the older
output. Condition on the full observed mask of such returns in
raw[3:] by setting precisely those equality classes to zero.
Otherwise use the selected profile. Generate a fresh arbitrary
ring with labels 17 and 36 at ranks 0 and 1 and choose a uniform
book from N943's 400 normalized books. The 37-code profiles
uniformly remove four nonzero codes other than 1 and -1.

Use four profiles, with 8,192 trials each, seeds 949000+i:

1. Uniform nonzero inputs among 40 codes.
2. Uniform nonzero inputs among 36 codes.
3. Among the same smaller books, nonzero weights proportional
   to 1/r for r=1..36 after a fresh random ordering of the codes.
4. Uniform among 36, but at the first visit to a nonzero input
   class copy the previous nonzero input of that panel with
   probability 1/4 when one exists. Subsequent visits reuse the
   assigned code, regardless of the previous input at that cell.

Each full synthetic trace is a case. Count distinct skipped
literal trigrams among cells belonging to at least one N933 tie,
and report the full histogram and fraction at or above seven.
Also record total skips. Verify replay, zero mask, equality and
codebook invariants on the first 16 seeds per profile, and
independently regenerate those traces and all aggregate counts.
Keep every trial, no retries or ring or book selection on results.
Guard at 120 seconds per profile.

This is a sensitivity experiment under specified generators.
It does not condition on exact observed anchor triples, unknown
language, or other corpus patterns. There is no probability
claim about the real cipher, and the Eyes outcome is a proven
lower bound, not a measured skip count. Exact hashes, seeds and
zero-based, header-inclusive, half-open coordinates.

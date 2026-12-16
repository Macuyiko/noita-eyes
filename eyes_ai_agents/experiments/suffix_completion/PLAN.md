# Closed two-eye register

Use external raw0 and common literal warmup raw[1:3)=(66,5).
Decode raw[3:] with a 37-input register on every ordered pair of distinct
eyes. For each middle eye and input, complete a bijection from preceding
eye to emitted eye, with both distinct from the middle eye. This gives a
permutation of all states per input. Choose disjoint matchings to ensure
unique decoding at each state. All four gap/policy choices, one greedy
coloring and one deterministic matching pass each. Greedy failure is
unresolved. The exact falsifier for each claimed key is literal replay
or any failure of a complete bijection or unique readout.

Verify matching on a known small Latin-square plant and a damaged case.
Fit transition admissibility on all known body eyes, including where
tie hypotheses are reserved. Under trimmed policies only, freeze the key
before checking generating ties omitted from training. This is a
constraint reserve on exposed ciphertext, not a plaintext forecast.

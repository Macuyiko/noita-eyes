# Which Caboose ties rule out the trigger-30 wheel?

With all four N577 alignments held fixed, the pairing test
finds three inclusion-minimal sets of Caboose offsets that
exclude the trigger-30 two-wheel model:

- {1, 7, 8, 10}
- {1, 2, 5, 7, 10}
- {2, 5, 7, 8, 10}

The same three sets occur with both entry conventions.
Removing either offset 7 or offset 10 from the full policy
removes the contradiction found by this test. Both precede
the candidate gaps. They are second occurrences of exact
ciphertext repeats: offset 7 repeats offset 0 in all four
copies, and offset 10 repeats offset 1 in all four copies.

Holding all other ties fixed, just one copy can be isolated
to remove the certificate. There are three such choices:
W1 raw 47 at offset 7, or W1 raw 50 or 80 at offset 10.
The other 37 single-copy isolations remain excluded.
That result describes sensitivity of the model to the
plaintext-tie hypotheses. It does not show that any of the
three ties is false, or that a wheel fits once a tie is removed.

In each policy, 931 subsets were run and 93 skipped because
they contain a certified smaller exclusion. The 928 remaining
subsets have no exclusion from this screen. Raw transition
audit replayed all minimal and single-isolation exclusions.
The known planted wheel passed. All 1036 cells and candidate
windows were already exposed. Hashes and exact coordinates
are in pair_core.json.

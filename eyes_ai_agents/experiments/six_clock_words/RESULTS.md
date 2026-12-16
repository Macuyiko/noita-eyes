# Which repeated inputs can the six-step spare clock support?

Tested the N1039 AABABB spare clock with arbitrary per-panel clock phase, the same two initially held labels and the same initial active deck across panels, and an arbitrary fixed permutation F of the other 81 positions applied each tick. All inputs selecting active positions were allowed. Choosing a phase changes the spare schedule only. Both ordinary headers and a common deck reset following external headers were tested on the previously exposed full nine panels, with no language claims, scoring, or holdout.

| Trimmed alignment (zero-based raw half-open) | Corresponding inputs | Minimum differences, ordinary / external |
|---|---:|---:|
| H3 E4[69:102) and W4[72:105) | 33 | 1 / 1 |
| H5 W1[30:57) and E2[35:62) | 27 | 0 / 0 |
| H1 E2[40:71) and E2[75:106) | 31 | 5 / 5 |

Each minimum has a separate verified physical key, all using 81 active heads and reproducing the complete relevant ciphertext. The joint optimum has not been determined. No common key can attain all three minima: H5 exact plus only five H1 differences already has no solution. At least seven of the combined 91 comparison equalities must fail with any one key. This counts distinct pair comparisons even where an E2 tick participates in two comparisons. Complete equality on any two of these passages is impossible because only H5 can be fully equal individually.

## Derivation and verification

For each possible pair of initial spares, retain only phases that allow each requested output to be read across each entire panel. There are 5,256 viable ordered pairs for ordinary and 6,480 for external headers. In a frame moving with the active shuffle, the ciphertext and spare phase fix the initial slot token of each emission. An equal-head comparison between ticks i and j therefore requires token(i)=F^(j-i)(token(j)), with F expressed on the initial active tokens. All comparisons in one aligned window have the same j-i, so inconsistent sources or destinations imply a missing equality. Branching on which member of each conflicting pair to discard gives the exact minimum discards for partial injectivity. The six constructive keys attain these lower bounds physically, which proves the separate optima for the full mechanism.

For the joint test, enumerate all repairs up to the single-window optima and check consistency of powers 3,5,35 on each connected component. A difference in potential around a closed walk must be a multiple of that component's cycle length. Distinct token names need distinct residues on that cycle. Failure is conclusive; passing components alone do not establish a key. The independent Python check derives origin tokens by substituting actual initial labels in a symbolic spare simulation, verifies sampled trajectories by literal swaps, and reproduces the impossibility of combining H5 exact with H1 at five errors. It checks 761 distinct joint equation graphs for ordinary headers and 936 for external ones after canonical renaming. H1 has just two internal equation patterns per framing across the eligible initial holds and phases.

A generated full-length 37-input control with the same clock and all three repeated input sequences passes the joint check. Independent forward playback re-encrypts every planted and actual witness cell. Results and exact keys are hash-pinned in result.json. A width-37 key for the Eyes, shared plaintext, or a historical routing rule has not been recovered.

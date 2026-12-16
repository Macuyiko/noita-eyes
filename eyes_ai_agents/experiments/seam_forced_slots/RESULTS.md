# N431. Forced slots at the E4/E5 seam

Across all five locally feasible N430 branches, the E5 read
head is the physical slot holding card 62 in E4 immediately
before the gap. The second hidden slot is the one holding 38
in that same E4 deck. Both values are forced by UNSAT of their
negations in every branch.

For P4 and the retained seam, the mandatory pairs are
38 with 79 in E4 and 38 with 62 in E5. The support queries
also fix which side moves 26 and which moves 78. Their
partners are not fixed by the tested local constraints.
For P4_data the mandatory pairs are 26 with 78 and 38 with
62. These are cards used to name physical slots at the seam,
not global ciphertext or plaintext substitutions.

All 90 queries completed. The checker verifies coverage and
physically replays all 30 SAT counterexamples against both
raw maps. UNSAT queries use the frozen local bit-vector
model. All 1036 cells loaded, raw0 external, all exposed.
No global key or plaintext recovered.

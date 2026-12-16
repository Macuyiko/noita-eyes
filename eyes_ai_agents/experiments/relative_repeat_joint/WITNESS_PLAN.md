# Physical witness for the early four-copy and stutter constraints

Try to realize all four early copies with identical step-ratio codes and
attain the single forced E1/W1 code difference. This tests joint physical
compatibility, which the complete observed-path graph does not decide.
Use affine maps from the first copy to the other three, plus a map on the
four-cell stutter prefix. For each sampled set of multipliers, propagate
symbolic affine rank expressions and enforce the loop equations in the
largest component. Test at most 256 multiplier sets and 48 compatible
translation samples each. Search the placement of the other components
with a 200-node bound per translation set. Stop at the first physical
witness. Verify all four tapes and the stutter by direct modular division.
Failures under a cap are inconclusive. All windows are retrospective.

# N417. Stable-head marker hypotheses for 0 and 27

For either seam repair, assigning all body occurrences of 0 to
one plaintext symbol and fixed read head reaches a collision-free
transport fixed point. Assigning all body occurrences of 27 to
one fixed head does too. Both also survive the stronger common
reset, one-hidden-slot involution branch. Of the three other
cards with matching body counts, only 12 in the stronger branch
forces a collision. These are compatibility checks on exposed
data, not evidence that the two cards are markers.

A stricter hypothesis says that 0 is the only ciphertext
representation of its marker. This contradicts all three
equality policies. For example E1 raw 32 emits 0 and E2 raw
37 emits 78, yet the policy assigns them the same plaintext
symbol. The body occurrences of 27 do not occur in any of
the original equality groups, so this direct check is silent.

The checker verifies raw occurrences, marker group expansion
and all forward closure proofs. The inverse survivors were
also checked for hidden/read overlap. All 1036 cells loaded,
raw zero external. The 27 at E4 raw zero is not a body event.

# Repeat constraints behind the W1 pair core

Use N537 W1 raw[20:92) and the same two fixed assumed
pairs. Remove repeat interior-head constraints greedily
in ascending raw order if infeasibility survives, keeping
the pair constraints fixed. Use a two-second cap per
deletion. Audit the remaining system with a different
Boolean/pseudo-Boolean encoding. Check that either pair
alone passes. All target data previously exposed.

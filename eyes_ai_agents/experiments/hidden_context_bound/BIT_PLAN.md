# A decoder that tracks one bit from the emitted eye

State is (current eye, bit). The next emitted eye updates the bit
by a shared two-entry function for that eye. First test only
identity or flip, then allow reset to either bit as well. Require
that equal-input observed transitions form partial permutations,
and that the same source state and next eye determine the
destination state. Replay a colored input table when possible.

Test full and entry-trimmed N577 ties with free raw-0 bits.
Separately require the common raw-1 eye to have the same bit.
Repeat on the deduplicated N578 full and repeat-only additions.
Input bits and table functions are found by SAT, one call per
distinct policy, reset and model. Use 100000 conflicts per call.
Try the same encoding with a reversible planted parity decoder
and a plant with a constant-bit update on observed branches.
Inspect disagreements with independently computed true plant
states, with compatible alternative assignments allowed.

The first SAT witnesses are compatibility only. They use all
known data and are evaluated by literal replay, not a holdout.
Compute the actual number of observed states and code count.
All target inputs and alignments already exposed. No language
fit or arbitrary enlargement of the bit rule.
## Sparse parity follow-up

For the shared raw-1 parity model, express each bit as the XOR
of flip flags on the path from raw position 1. Test every key
with zero, one, or two flip eyes, and the complements of those
keys. This is a frozen finite budget of 6974 candidates per
policy. Record all passing sparse keys, and replay the first
minimum-toggle key through every transition. Compare the keys
satisfying the three long windows with the stutter and Caboose
policies using identical candidate inventories. All windows
are pre-exposed; this is a sensitivity and compression check,
not an independent prediction. Cross-check the linear
equations by literal replay for the minimum keys.

For every sparse-policy result also report the rank of its
affine equations, and replay each passing one-eye key. This
distinguishes identical affine spaces from agreement only
within the sparse inventory.

# Three-slot shuffles force a rooted tree and identify the return word

In fixed-head XGAK on 83 slots, assume the updates act
transitively, each input moves at most three slots, forward
and reverse decoding are unique, and adjacent ciphertext
doubles are impossible. These premises force **exactly
41 inputs**, and the shuffles form a rooted tree.

For input u, let h(u) be its read head and t(u) the slot
whose card moves into h(u) under that input's permutation
of indices. The emitted card sits in t(u) afterward.
Forward uniqueness gives distinct heads, reverse uniqueness
distinct tails, and universal no doubles keeps the two sets
disjoint. Therefore there can be at most 41 inputs. Moving
at most three slots joins at most two connected components.
Connecting all 83 slots needs 82 merges, so every input
must rotate exactly three slots and the upper bound is met.

Each rotation joins its own head-tail pair to one other
slot. Contract all 41 disjoint pairs. The remaining 42
vertices include one spare slot. The 41 attachments are
connected, hence form a tree. Following each pair's
attachment leads toward the spare slot. In the original
slots the rotation sends tail to head to attachment to tail.

## The five observed returns

For three consecutive inputs u,v,w the first and last
outputs are equal exactly when the middle update maps
the head of w to the tail of u. This happens in two ways.

| Input word form | Necessary attachment |
| --- | --- |
| u,v,v | The child v attaches to the tail of u |
| v,v,w | The child v attaches to the head of w |

The child differs from the parent. Thus each distance-two
ciphertext return forces exactly one adjacent input repeat.
The five return triples start at W2[21], E3[27], W3[26],
W3[76] and W3[94]. This excludes the simplest tree in
which all inputs attach directly to the spare slot.

If only one input attaches away from the spare slot, all
five returns encode the same **three-input word**. With a
head attachment it is child, child, parent. With a tail
attachment it is parent, child, child. This is a necessary
input alignment supplied by the mechanism, independent
of the other proposed alignment policies.

All 169 distinct Eyes equality patterns of widths three
through ten have verified local witnesses for the general
tree and for both one-attachment variants. All five
anchored 17-cell windows also have verified local witnesses
for each variant. The common return word was imposed in
those windows. Each local window has its own unknown entry
deck. A jointly consistent trace or historical plaintext
remains open.

## Joint E1/W1 prehistory constraint

If E1 and W1 have a shared raw-3 starting deck, unique
forward decoding forces identical inputs through their
identical raw [3:25) prefix. Their first discrepancy at
raw 25 then requires differing inputs. If their inputs
match over the hypothesized stutter [33:50), their fixed
relative deck permutation there moves at least seven
labels: 20, 25, 26, 40, 51, 54 and 65. One differing
input pair changes the relative permutation by a product
of two three-slot updates and can move at most six labels.
Therefore at least two inputs differ in raw [25:33).
This result uses the stutter hypothesis and shared start.

## Validation

Six complete positive source traces and every local witness
were independently replayed using literal permutation arrays.
The auditor checked the lag-two rule against all 137,842
input triples across the root-star and random-tree books.
Both one-attachment controls with inserted return words and
all actual anchored cases passed. The independent audit
rebuilt all pattern counts and every highlighted coordinate.
The corpus, plans, controls and key hashes are archived.
All 1,036 cells and window locations were exposed, with
zero-based, header-inclusive, half-open coordinates and
explicit raw-3 body entry. No held-out prediction or
language/model fit is claimed.

# Common input-word cores after a full-domain nonce

Assume a common root deck of unique labels. The first public symbol in
each panel names a card at any root position h, emits it, swaps positions
h and h+D modulo n, then rotates the whole deck by S. Subsequent inputs
select positions in the same fixed read set (front0..K-1 here), with the
same update. The first labels are distinct, hence their root heads differ.
Let H be those first labels.

If all m panels share a following body ciphertext prefix c1..ct disjoint
from H, there exist nested nonempty sets of panels sharing the ENTIRE
input word through that prefix. At each NEW body label at most one panel
is discarded, including the first body label; repeated labels discard
none. In particular there is a common-word class of size at least

    max(1, m - number_of_distinct_body_labels_so_far).

This is conditional on a specific cipher and initialization hypothesis.
It does not identify the historical cipher, input letters or language.
Universal no-doubles is not a premise; D/S can wrap or be zero.

## Proof

A card outside H was not actively selected by any initial nonce. Because
h->h+D is bijective and nonce heads differ, at most one initial swap
passively touches it. Immediately after the initial nonce updates its
position therefore agrees in all but possibly one panel.

Start with all panels before the body. Among panels with a common earlier
body input word, the same position permutation has been applied since the
nonce. Thus any new shared nonnonce card still has one common position,
with at most one exceptional panel. Retain the largest complete class of
matching heads, discarding at most one. A singleton remains nonempty.
Retaining only these panels keeps their ENTIRE head word common.

For a repeated label, the current surviving panels also survived when
that label was read earlier. Its position was equal at that common read;
their common position-permutation updates preserve equality afterwards.
No further panel is discarded. Induction yields the stated bound, with
a possible loss at the very first body cell. No assumption of equal
plaintext for a later ciphertext isomorph is used.

N889's ordinary-first version starts with all panels alive at the first
body cell and has bound m-distinct+1. That stronger base uses a restriction
on the initial heads and universal no-doubles. It cannot be imported here.

## Concrete sharp83-card constructions

Both are exposed-prefix fixtures matching actual first labels and the
following66/5 symbols, not full1036-cell key fits. Full keys and exact
state/input hashes are recorded in result.json/input_hashes.json.

At n83,D36,S1,bodyK37, put the nine first labels at nonce heads37..44 and82,
and card66 at root35. After nonce updates66 is at body head36 in eight
panels and head0 in the last. Thus eight, not nine, share the first input.

For the two-cell bound, use nonce heads37..43,81,82, put66 at root35 and5
at root34. Seven panels use head word(36,36); the last two use(36,0) and
(0,36). All nine emit the same body prefix[66,5]. Largest whole-word
class is exactly7, not the8 required by the ordinary-first bound. Each
body column individually has an eight-panel majority; those majorities
lose different panels. Whole-word agreement is the relevant constraint.

## Scope and checks

Finite validation exhausts all D/S at n5/K2 and n7/K3 with every distinct
nonce group of size3/4, plus n9/K4 with every group of size3, through body
depth4. This yields10609 parameter/nonce-group configurations and284342
canonical physical prefixes, including110707 repeat-label cases. Reversed
labelled roots reproduce all canonical traces. The independent stationary
card-location auditor enumerates maximal nested subset choices and replays
all568684 physical prefixes. This validates the proof/implementation, not
all83! roots or infinite lengths by enumeration. The general induction and
label-renaming equivariance supply the mathematical scope.

Separate physical counterexamples show failure if the prefix may contain
nonce labels, roots may differ, or nonce labels may repeat. They retain
universal no-body-doubles parameters even though that law is unnecessary
for this proof. Header-to-body doubles remain legal in the nonce protocol.

Applied symbolically to the full corpus: all9 share body[66,5], so at least
8 then7 share a whole input word. W2/E3/W3/E4/W4/E5 share[66,5,49,75], so
at least5/4/3/2 survive through that four-cell word. Membership is unknown;
no named letters or entire equality policy is forced. No full target key
search or native solver is run in this experiment.

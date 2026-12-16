# Untested next mechanism: persistent fixed-pivot swaps

Hypothesis only; no new analysis/search, plaintext or Noita construction claim.
N09covered affine-base-before-top-swap with identity initial deck and<=42distinct
selectors. N40covered a nearest-repeat bound with<=30selectors, not unrestricted
homophonic82/83selector operation maps. Their outcomes must stay unchanged.

A distinct stateful codec may remove the arbitrary-initial-order obstacle:
initial common deck C, header h identifies a fixed pivot position C^-1(h).
Emit the card in chosen nonpivot slot r, then swap r with the pivot. Plaintext
is H(r), with homophonic slot map H. Pivot changes by panel header; this is NOT
the ordinary fixed-top/shared-reset model secretly expanded after failure.

Write R(card)=initial card label of its CURRENT slot, and F(x)=H(C^-1(x)).
Initially R(card)=card and head=h. For observed body card c, operation carrier
is x=R(c), output letter F(x), then R(head)=x, R(c)=h, head=c. Thus arbitrary C
is absorbed into F; its literal order cannot be claimed recovered. Inverse
tracks slot->card and swaps chosen carrier slot with h. Excluding carrier h
mechanically prevents adjacent identical outputs, including header->firstbody.
It is a persistent alphabet update, unlike N26restored previous-output omission.

Before use, prove this gauge reduction with independent physical-deck replay,
complete tiny cases and global/per-panel relabelling equivariance. Then freeze
a full new generative protocol and fresh character-recovery gate; do not reuse
N172as calibration or promote the idea just because no doubles occur. New
selector-stream controls must preserve relevant state/equality/context effects.
The alternative standard fixed-top model in which header is a first IV swap
would retain an unknown common initial head; do not conflate it with this pivot
model or silently pretend its83choices were tested.

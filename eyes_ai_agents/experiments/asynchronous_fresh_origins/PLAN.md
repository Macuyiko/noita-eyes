# N878: fixed-partner origin basins and cross-time head inequalities

Frozen2026-11-16 before finite checks/extraction. Revisit N877's UNEXECUTED
asynchronous lead. Read N469 directed origins, N805 adjacent-circle inverse
and N876 fresh-output invariant. No new inverse-cipher family is claimed.
Proposed stronger inference: independent nonrepeating CT prefixes suffice;
compatible order of shared labels may be UNNECESSARY with a fixed partner
graph in a stationary frame. Must prove/test rather than inherit this claim.

Model: common arbitrary root, emit deck[h], swap h/h+D, rotate right S, n cards.
All D/S allowed. Alphabet/R arbitrary; no universal no-double/PT-word premise.
Full-domain first nonce also qualifies if same emit/update from common root.
Do not extend to general f/P if removing the shuffle changes partner function
with time. Actual proof/extraction is raw-header-inclusive aligned roots but
allows different raw target times t,u.

Let T be the UNION of labels in two prior prefixes, U its complement. Each
prefix has no INTERNAL repeated label. A card's first emission occurs at an
initial slot of a label in T: before emission it can only move passively into
an earlier first-emission slot. All active stationary heads therefore lie in
initial T slots. An unobserved card can move only backwards along h->h+D,
through those T slots. Distinct U origins have disjoint reverse basins, since
the partner graph is a function. Thus distinct target labels absent from BOTH
prefixes cannot have equal stationary heads:

    h_left[t]-t*S != h_right[u]-u*S (mod n).

Shared-label order is not used. Repeated labels within a prefix, targets
already seen in the OTHER prefix, or nonstationary conjugated partners must
not be silently admitted.

Finite validation30s guard: n3/4/5, identity root (label rename covers all
roots), all D,S, ALL ordered distinct CT prefixes through length n-2 for
both panels (including empty), all distinct target labels absent from union.
Literal rotating decks vs independent stationary positions/origin-basin
membership. Count order-inverted shared-prefix cases explicitly. No SAT.

Premise controls fixed before tests:
1. N876 negative reuse control n9D8S2R026 words6002/2022 ->CT6764/2765,
   at t=u=3 new4/5 share head2 after an INTERNAL repeat in panelA.
2. Union freshness essential: n5D1S0R02 words00/20 ->CT01/20; at t=u=1
   local-new1/0 share head0, but target0 appeared in OTHER prefix.
3. General f/P limitation: n5 rootidentity,f=[2,1,2,3,3], post pushforward
   P=[4,1,2,3,0]. Words A[0,4], B[1,4,0] expected CT A[0,2],B[1,0,3].
   Compare t=1,u=2: prefixes internally unique and compatible; fresh targets
   2/3 have same P^-clock head0. f and P do not commute. Must reject that
   extension, while preserving the specific Naugam theorem.

Actual full1036 sole corpus: all36 row pairs and ALL target times whose own
prior prefixes are internally unique. Require different targets absent from
both prior prefixes. Record exact t,u/prefix sets and shared-order inversion;
constraint is symbolic in S, not an assumed plaintext equality/alignment.
Compare same-time subset vs N876's131 constraints. Sixteen global bijective
label renames must preserve coordinate sets. No post-reuse restart within a
panel; no key fitting, prediction/pvalue/PT language/mechanism identification.

All actual data preexposed; raw0based/header-inclusive/half-open. No silent
truncation: proof explicitly only concerns stated prefixes, full corpus
loaded/hashchecked. Exact input/code/control/result hashes; append ledger
after independent audit. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

# Concrete selected-packet face rule fails on history alone

The proposed three-packet/local-face cipher is reversible, perfectly
isomorphic under tile relabelling, and universally avoids immediate ciphertext
doubles. **It cannot generate the Eyes from a common initial packet grouping.**
An independently checked history-only certificate excludes every possible
three-face packet containing the initial blank, under both raw0 framings.
No H1/H3/H5/stutter plaintext equality is needed for this final exclusion.

This is an exclusion of the concrete rule and the necessary history properties
below, not all local-face mechanisms, Naugam, general state machines or a
language. N815's necessary localC3 frame-geometry witnesses remain valid.

## Construction and invariants

prototype.py supplies encrypt()/decrypt() and reverse-step functions. There
are28 packets of3 positions, one blank and83 tiles. Reference packet0 is the
pivot. Command(b,f), b1..27,f1/2, reads face f of packet b. Put c=1+b mod27.
Update the frame by packet cycle0->b->c->0, applying phase+f on the0->b
transfer only, and swap the read tile with the blank. There are54 commands;
neither54 nor the benchmark's37 selected commands is an inferred alphabet.

The read head has phase1/2; the inverse head has phase0 in packet c. The two
head sets are disjoint, so no pair of commands immediately returns the blank
to the previous tile and no adjacent ciphertext double is possible. In the
frame's nonblank coordinates, each command emits at a fixed input-specific
head and applies a fixed tile permutation, proving uniform relabelling
isomorphism for any two tile-deck states under the same inputs.

Packet transfers preserve a packet's face origin except when it is read and
becomes pivot; then its origin changes by the nonzero f. Therefore:

1. Consecutive blank locations are in different packets.
2. Successive visits of the blank to one packet use different physical faces.

These properties do not depend on the cyclic neighbour c, packet order, or
the initial phase origins. They are necessary for the broader selected-packet-
only/nonzero-origin-change rule with common initial packet membership.
Allowing f=0, rotating unselected packets, auxiliary outputs, or different
initial packet memberships across messages lies outside this exclusion.

## Full-history result and direct certificate

Derive the entire blank-location path by replaying tile swaps. Initial token0
is blank, token c+1 is the initial slot of tile label c. Consider every one
of C(84,3)=95284 possible packet triples. A packet is rejected if a blank move
stays within it, or if successive visits to it return to the same face.

| First symbol | Surviving triples over all histories | Tokens covered | Triples containing initial blank |
|---|---:|---:|---:|
|encrypted|9|13|0|
|external|7|10|0|

In particular no three-face packet can contain token0. The reduced certificate
history_only_certificate.json lists all3403 choices {0,a,b} and an explicit
panel/visit pair violating one of the two rules. It is generated and directly
checked by the independent auditor. This post-evaluation proof reduction uses
fewer premises from the registered model, without changing the recipe or
refitting a witness. It needs no transported word maps or solver status.

The registered combined search also exhausts all four N815/N814 frame/equality
cases at its root in0.050..0.053s, because the same history whitelist cannot
cover the blank. H5 entry trimming cannot affect this history-only proof.
Both framings assume common initial packet membership, not an arbitrary
header-selected regrouping. For an external header1027 cells are encrypted;
all1036 sole-corpus cells are loaded in every case.

Certificate coordinates explicitly use blank visit index k=state after k
encrypted cells; its preceding raw symbol has index k-1+external. The main
analysis retains raw zero-based/header-inclusive/half-open coordinates.
No cross-panel transition or truncation is introduced.

## Full physical controls and independent verification

2920 exhaustive small command words (3packets through length5,4packets through
length4) pass encode/decode, reverse histories and no-doubles checks.32 seeded
key-relabelling cases confirm isomorph covariance. Independent flat-slot and
literal packet-list codecs reproduce every small history. The packet-list
codec explicitly tracks that each packet's face origin changes only on entry
to pivot; reverse histories restore both packet order and tile board.

Two fresh full physical sources816000/1 use encrypted/external raw0, random
83-tile keys, and37 selected commands spread over all27 nonpivot packets.
Direct random input-class assignment enforces the four declared word ties,
with no optimizer/resampling. Both use all83 tile labels and all37 commands.
Independent codecs replay/decode/reverse all2063 encrypted source cells and
check every supplied input tie and known geometry/history key.

The necessary partition search fits both controls (488/526 allowed triples,
31/18nodes), but only source1's true packet partition is recovered. Source0
has a different compatible partition. Thus this necessary test is not a
unique generating-key recovery method, even on the physical controls.

Forty seeded n6/n9 tests agree with ALL40/2240 cyclic triple covers. All20
negative branch trees are independently checked. Actual/source whitelists
are independently rebuilt by directly filtering blank visits to each candidate
packet, rather than producer interval/hitting-set constraints. Ordered-pair
classes and branch choices/closures are audited using N815's independent
graph-walk/batch-saturation utilities. Every actual root proof and all6806
history-only blank-packet rejection witnesses pass. Audit3.748s; producer0.559s.

All actual data and prior map hypotheses were exposed. No holdout/forecast/
null p-value or independence among overlapping framing cases is claimed.
Source key hashes in inputs.json; corpus/prototype/solver/dependency/input
hashes in result.json; audit pins result/checker and the direct certificate.
Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

The concrete encoder is illustrative and excluded here; no historical key,
mechanism, language or plaintext is established. Related N702/N707 physical
failures involved27face triples+2aux/raw pivot rules, not this84-slot moving-
blank/three-packet frame. Those earlier necessary fits were not treated as
either proof or a blanket ban for this different construction.

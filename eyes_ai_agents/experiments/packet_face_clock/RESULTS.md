# Constant global face clocks do not rescue the selected-packet rule

Both nonzero clock values fail the exact initial-blank-packet screen, under
both first-symbol framings. **All6806 oriented packets are rejected in every
case.** The independent auditor checks every rejection and independently
enumerates the complete same candidate space. No plaintext-equality,
language, alphabet-size or isomorph hypothesis supports this exclusion.

This is a separately registered extension of N816, whose zero-clock failure
remains unchanged. Together they close the three constant g values for this
specified command family with a common initial oriented packet grouping.
They do not exclude arbitrary local-face updates, packet-dependent clocks,
universal no-double rules using different restricted head sets, or different
initial oriented groupings across panels. No key or plaintext is recovered.

## Fixed construction and history equation

There are28 packets of3slots,83 tiles and one blank. A command selects b1..27
and f in F3 excluding g. Put c=1+b mod27. Cycle reference packets0->b->c->0,
advance every packet by g, add phase f on the selected packet's transfer to
pivot, and swap the read tile with blank. prototype.py supplies full
encrypt/decrypt/reverse functions.54 commands exist per g; all subsets of
these commands retain the necessary history rule tested here.

Read phase is g+f; inverse phase is -g. Since f!=g in F3, those phase sets are
disjoint, so all command pairs avoid immediate ciphertext doubles. Frame
updates are fixed input-dependent nonblank-tile permutations, giving uniform
isomorphism under tile relabelling. This is an illustrative, excluded recipe.

For two successive blank visits to one packet at visit indices j<k, let d be
the oriented physical face difference. The packet's origin advances g per
step between visits and receives f when selected, so:

```
d = g*(k-j) + f  (mod3),  f != g
```

Hence d cannot equal g*(k-j+1). Consecutive blank locations also cannot be in
the same packet. These are necessary facts independent of initial packet
order, phase origins, neighbour assignment or plaintext labels. For g0 they
reduce to N816's nonzero face-return condition; prototype clock0 operations
match N816 exactly.

## Complete initial-packet test

Token0 names the initial blank slot, token c+1 the initial slot of tile c.
The initial blank packet must be one of3403 mate pairs with two cyclic
orientations, giving6806 candidates. Replay every panel's full blank path and
check each candidate's consecutive visits. Each rejected candidate retains an
explicit panel/visit counterexample in result.json.

| First symbol | Clock g | Oriented blank packets tested | Survivors |
|---|---:|---:|---:|
|encrypted|1|6806|0|
|encrypted|2|6806|0|
|external|1|6806|0|
|external|2|6806|0|

All four screens finish well below60s; no timeouts or partial searches. Since
no possible blank packet exists, the conditionally registered whole-partition
search is unnecessary and was not run. H1/H3/H5/stutter maps are unused by
these actual screens; changing their entry policy cannot repair the failure.
The g1/g2 families are conjugate under reversing cyclic orientation, not
independent replications. All data were previously exposed; no null p-value.

The common initial oriented grouping assumption is material. Per-panel cyclic
phase origins or packet orders are not fixed by the history proof, but it
does not cover header-selected regroupings or independent orientation changes.
All1036 sole-corpus cells loaded; raw0external encrypts1027. Raw coordinates
remain zero-based/header-inclusive/half-open. Certificate indices explicitly
refer to blank visit k=state after k encrypted cells; its preceding raw
symbol is k-1+external. No cross-panel transitions are counted.

## Physical controls and independent verification

8760 exhaustive small words cover all2920 N816 test words for each g0/1/2.
Forward/decode/reverse and no-doubles checks pass.96 seeded key-relabelling
histories pass covariance. Independent flat-slot and literal packet-list
codecs reproduce every word and validate the phase-gap equation on visits
to every physical packet, then reverse the histories exactly.

Two fresh physical sources817000/1 use g1/g2 and encrypted/external raw0,
random tile keys and37 benchmark commands spread over all27 packet choices.
Both use all83 labels/all37 commands and enforce the four declared word
equalities by direct input-class sampling, with no optimization/resampling.
Independent codecs encode/decode/reverse all2063 source cells and check those
ties and keys. The initial-packet screen finds4/3 compatible oriented packets,
including the true one. Thus it is not complete key or necessarily unique
packet recovery, even on the controls. Controls calibrate semantics, not
target-matched hardness or a historical-key distribution.

Independent audit PASS,0.670s. It derives blank paths using a physical tile
board rather than inverse location tables, filters complete packet-visit
lists, and checks effective f=d-g*(k-j) rather than the producer's forbidden
delta equation. It checks all27224 actual counterexamples and all source
survivors/rejections, as well as both independent codecs, source keys/input
ties and exact clock0 correspondence. Producer elapsed0.483s total.

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Source key hashes in inputs.json; corpus/prototype/input/code/N816 dependency
hashes in result.json; audit pins result and independent checker. No mechanism,
key, language, plaintext or general Naugam/local-face exclusion is established.

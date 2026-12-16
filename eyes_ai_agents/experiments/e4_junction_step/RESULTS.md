# N1134: the E4 junction also needs a non-sparse single update

Retrospective (`data/corpus.json` SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`).
Zero-based, header-inclusive, half-open; positions on E4.
Command: `uv run --no-project python -B experiments/e4_junction_step/run.py`.

## Premise (hypothesis)

This uses the same conditional premise as N1066 at W4[67]: right-update permutation state,
equal updates on both flanks, and exactly one extra update in E5 (and W4)
relative to E4 between the flanks. N1133 located that junction near E4[38..56]:
E4/E5 0 to +1 and E4/W4 +1 to +2, while W4/E5 stays one bijection. It is
disjoint from the W4[67] cells used by N1066.

## Observation

All feasible two-flank splits were scanned, with the flank start in E4[21..29], the
break at any consistent end, and a gap of at most 8. The best E5-side split
(E4[24:46) at 0, E4[46:68) at +1) yields 5 arrows. **All 5 are moved**:
5->19, 10->7, 34->55, 49->48, 79->32. Every feasible split with at least 5 arrows has
5 moved, so the update moves at least 10 labels, in at least 5 transpositions.

The W4-side arrows (E4/W4 +1 then +2) are the same arrows carried through the
locked W4/E5 map for 4 of 5. The fifth differs (W4 66 maps to E5 57, not 79), which
matches the one triangle disagreement in N1133. So they are not an independent
second estimate.

## Reading (conditional)

N1066 found 9/9 moved arrows at W4[67]. Here 5/5 are moved at a second,
non-overlapping junction. Under the premise, 0 of 14 arrows is fixed. An update
that moves only a few of the 83 cards would leave most arrows fixed. So both
junctions point to single updates that move a large part of the deck, or else the
one-extra-update premise is wrong at one or both. This excludes sparse single
updates only under the stated alignments and premise. No significance is claimed,
and the alignments were selected from exposed data.

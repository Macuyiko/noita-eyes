# A finite search frontier linking the two decks before the insertion

The unfinished task is now a list of **82,084 candidate pairs of private
update histories**, rather than two unrelated local decks. None is yet a
key or a proven common-deck solution. No W4 right-flank symbol was used.

In the N1181 model assume one common deck at the fork before raw 21; this
is necessary under common body reset because the 20 preceding emitted
symbols agree and decoding is deterministic. W4 then has 13 private moves
([21:34)), E5 has 12 ([21:33)). Every pair of binary trigger tapes induces
known slot frames FW, FE. Let q(label) be the label's slot at the fork.
Each left pair x=E5[33+i], y=W4[34+i] under the shared-head hypothesis
requires q(y)=FW(FE^-1(q(x))). Subsequent shared moves cancel from this
equation. The 33 rows therefore constrain the two private histories even
before choosing any of the 33 shared heads. For instance 32 -> 30 -> 71
-> 73 must occupy successive points on one orbit. Private emissions give
domains for the very same slot variables, including W4/E5's common 21 at
raw 22.

| Test on the Eyes | Remaining |
|---|---:|
| All 13+12 binary decisions | 33,554,432 pairs |
| Exact private-arm slot matches (3,699 W4; 1,949 E5) | 7,209,351 pairs |
| First two fork columns consistent under the two simple mode rules | 4,532,576 pairs |
| Intersect both private-arm domains, first aligned read windows, reject empty domains or colliding singletons | 593,740 pairs |
| Embed each left-map component separately respecting those domains/occupied singleton slots | **82,084 pairs** |

Separate components may still claim the same slot. Nor does an orbit
placement alone implement the 33 subsequent physical reads. These are
necessary filters only. No assertion of actual spaces, common plaintext,
or historical reset. Both planted common-deck bridges retained the exact
generating pair (56,265 and 47,300 surviving pairs). A global rename gave
the identical Eyes mask list; this checks invariance, not significance.
Literal replay checks every single-arm matching witness. A separate
Python edge traversal checked sampled native decisions (91 for Eyes/rename,
101 and 436 for plants), not every native rejection. All data previously
exposed. Coordinates raw zero-based header-inclusive half-open.

`candidate_masks.u32.gz` contains the Eyes pairs, little-endian uint32
`(W4_mask << 12) | E5_mask`; a set bit t means head zero at raw 21+t.
The raw packed hash is in `transport.json`. Reproduce with `uv run
--no-project python -B experiments/fork_bridge_census/run.py` and likewise
`transport.py`. The latter uses the locally pinned Docker compiler.

Next: pack the component orbits into one fork deck while decoding the
33 shared cells. At a first use, choose a placement of the whole component;
on a repeated use its fork slot is already bound and its head is forced by
the current frame. Reject out-of-window reads immediately. Validate that
both true planted tapes can extend without giving the algorithm their
deck. For any physical target survivor retain the forecast split of N1181:
W4[67] supplied, E5 right stream as covariate, W4[68:101) masked. Test
whether the common deck reduces the N1181 exact single-partner supports;
failure to *find* a partner does not prove it impossible.

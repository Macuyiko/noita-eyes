# N757: literal prefix boundaries are not row-pair resets

All1036canonical symbols and3108raw glyphs are retained. An independent raw-row
formula reconstructs every triangle and agrees with data/corpus.json. This pass
does not try alternative groupings, fit a cipher, assert plaintext equalities,
or alter the canonical representation.

Every first strip consists of39+39glyphs and26triangles, interval[0:26).
Across all36unordered panel pairs, literal common prefixes beginning at canonical
position1first differ at positions3,6,10,21or25. None is exactly a strip boundary.
The36pairs share panels and are not independent observations.

E1/W1/E2 agree on[1:25), then differ in the final triangle of that first strip.
That last triangle uses raw coordinates(1,38),(1,37),(0,38), not three final
glyphs in each row. E4/W4/E5 agree on[1:21), then differ at triangle21, using
(1,32),(1,31),(0,32), five cells before the first strip ends. The first group is
visually near an edge; the second is interior. A universal row-pair reset at
these divergences is therefore unsupported. A deliberately authored first/last
cell role remains a hypothesis, not ruled out by this simple check.

The fixed first-strip difference visualization is [first_strips.svg](first_strips.svg).
Orange cells differ between the two panels; red brackets identify the first
differing triangle. All36prefix comparisons and raw coordinates are in
result.json/prefix_boundaries.csv; neither comparison picture was selected by
searching for a favorable alternative layout.

Raw neighbouring glyphs do repeat frequently:

|Neighbour relation|Pairs|Equal|
|---|---:|---:|
|Horizontal within rows|3022|620|
|Paired rows,column offset-1|1513|328|
|Paired rows,same column|1552|319|
|Paired rows,column offset+1|1509|293|

Thus zero adjacent equal canonical trigrams is not a universal no-repeat rule
on raw neighbouring glyphs. These are descriptive counts without a fitted null,
significance claim or cipher explanation. Full within-panel trigram transitions
number1027; after removing each first symbol there are1018body-only transitions.

## Audit of what old controls establish

A separately frozen fixed-window check of the16archived N234controls shows
that all four registered raw traces lose exact isomorphism in every control.
Their actual length/distinct/R/fixed-map counts are:

|Trace|Length|Distinct|R|Fixed map entries|
|---|---:|---:|---:|---:|
|E2[39:71)~[74:106)|32|26|6|0|
|E4[57:90)~E5[58:91)|33|30|3|0|
|E4[68:102)~W4[71:105)|34|27|7|0|
|E1[33:50)~W1[33:50)|17|14|3|10|

In particular E2's R6 also exceeds every archived N234global deranged maximum
(at most4). The old maximum report identifies E4/W4as the winner; it does not
show that only E4/W4is unusual. The stutter is not eligible for a fully deranged
metric because it fixes10labels. Absence at selected coordinates is not itself
a calibrated ranking: those coordinates were selected using the actual data.
The archived controls do not preserve the E4/W4anchor and cannot be silently
used as controls conditional on it. N759 performs that new conditional test.

Independent check: PASS, allcanonicalcells/rawglyphs/36prefixes/rawneighbour
counts and64archived fixed-window decisions. All input/code/coordinate/raw/SVG
hashes recorded. All positions zero-based/header-inclusive/half-open. This is
retrospective direct artifact analysis, not a decryption or reading-order proof.

# Direct cyclic BWT body-format gate, with periodic strings admitted

Motivation: the independently reproduced nine-marker!Fi route uses BWT; test
a direct body consumer without assuming a26-character alphabet or a deck key.
An external workbench reports negative body BWT checks; that result is not
inherited here. Exact model: each panel is one ordinary CYCLICBWT last column,
sorted by the canonical raw numeric alphabet0..82. h0uses allfullcells with
unknown primaryrow; h1excludesfirstcell and tests both header-as-zero-based
primary and header-minus-one. Also report whether ANYprimary can work for
each h1body, so a failure cannot be blamed on chosen header indexing.

No unknown alphabet collation, joined panels, reversed streams, arbitrary
partitions, move-to-front stage, run coding or fitted symbol mapping. These
remain outside this specific format gate. Direct BWT preserves the symbol
alphabet; it does not identify any character lookup or language.

For a columnLlengthn reconstruct all inverse rows bynrounds of prependL and
stable lexicographic sort. For EACHprimaryp, forward-transform that row by
sorting all its cyclic rotations. Require identical lastcolumnL AND the row
atprimaryp equal the decoded string. Do NOTrequire the returned primary be
the FIRSTduplicate row: periodic strings legitimately have duplicate rows.
Do NOTrequire a single LFcycle: valid periodic columns can have many cycles.
One validprimary gives format compatibility only, not decoded plaintext.

Budget all18fixed columns (9h0/9h1), all2063possibleprimaryrows, onceactual
and once N242copy-context/bigram control under identical rules. No language
ranking or primary selection by readable fragments; ASCII+32diagnostic display
only if a header-selected body passes. No statistical null/p-value.

Before actual: exhaustive all3symbol texts lengths1..6 (1092texts) must
roundtrip at their known primary, and every row of each valid column must be
accepted. Include constantperiodic/012012periodic fixtures withmultipleLFcycles
and nonfirst duplicate primary. KnowninvalidL(0,1)must reject BOTHrows.
Eighteen shape-matched random83symbol true-BWT plants (9full/9bodylengths,
seed260001) recover their full supplied plaintext at known primary. Same
allprimarybudget; no unknown-key/language recovery claim.

Solefull1036data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All fullpanels retained; h1body1027plus9headercells explicit. Whole-column
format check, no prefix holdout; all target already exposed. Raw positions
0based/headerinclusive/halfopen, primary index is separately named a sorted-
rotation ROWcoordinate0based (or explicit header1based conversion).

Independent checker uses occurrence-labelled LF inversion rather than matrix
reconstruction and exact forward last-column/primary consistency. Invalid
matrix and LF reconstructions may differ; compare validity decisions, not
their invalid decoded strings. Check everyprimary, periodic/recovery fixtures,
controls, code/input/plan hashes. Negative result excludes only the direct
numeric-collation onepanel cyclic format; no generic BWT/compression exclusion.

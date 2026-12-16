# Standard BlurHash: bounded format gate

Hypothesis: one panel encodes one ordinary BlurHash string, one canonical trigram
per base-83 digit. Shared alphabet size motivates the check; it establishes no
Noita connection, plaintext or image content. The frozen original upstream
Algorithm.md and TypeScript encoder/decoder at ref
712a47f946b98c30097eb1ada086ea00b18681ec are read as inert text only.

Primary rule: 1<=nx,ny<=9; first digit=(nx-1)+9*(ny-1); one scale digit,
four DC digits and two digits per remaining component. Thus total length is
6+2*(nx*ny-1)=4+2*nx*ny. Test both global h=0 and h=1, keeping every panel
intact apart from the explicitly hypothesized first cell. No padding, forced
image decoding, fragments, reordering or fitted digit map.

Budget: all 81 legal component sizes, one full pass over all nine full corpus
panels under h=0/1. First test necessary lengths under ANY label-to-digit
bijection; also report exact header-required lengths under natural numeric
digits. Falsifier: a panel's length is impossible for every component size.
One such failure defeats the all-nine standard format hypothesis. Impossible
under both h choices also survives per-panel choice between those framings.
No extension to modified BlurHash or generic base83 encoding is claimed.

Controls: apply one fixed global symbol relabeling (17*c+9)mod83 and verify the
same length-feasibility results with the same budget. It preserves every copy,
count and equality. This is an invariance check, NOT a significance test.
Recovery/sanity: syntactically valid zero-AC black fields for all81 sizes must
pass a direct size-flag length check; delete/append one digit to each and reject.
Check the documented upstream example too. Independently enumerate allowable
lengths from literal field sizes, not inferred visual output. Already-exposed
full1036 corpus, no fit, no unseen split, no image/key search. Record exact
corpus/source/code/plan hashes and canonical zero-based header-inclusive scope.

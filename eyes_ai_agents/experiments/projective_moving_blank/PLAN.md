# Projective moving blank: frozen numeric chart

Model: positions P^1(F83), infinity encoded 83. Initially tile c is at position
c and blank at infinity. A shared initial frame g(x)=a*x+b has a=1..82,
b=0..82. Input p in 1..82 moves the frame by g <- g T_p, where
T_p(x)=p-1/x; emit the tile at the new blank and swap it with the old blank.
All 1036 header-inclusive corpus cells are ordinary outputs. No plaintext ties.
This is a new moving-board model, not N491's direct projective output action.

Falsifier: exhaustively minimize the number of distinct input commands over
all 6806 frames on each panel's floor(4L/5) prefix (826 cells total). A lower
bound above 37 rejects only the frozen numeric-chart, common-reset,
at-most-37-command model. Any no-double trace has an inverse without that cap;
replay alone has no identifying value. Arbitrary tile charts remain open.

Budget: exhaustive 6806 keys/case, 120 seconds/case; two planted full-shape
37-command sources seeds 794000/1 first; then actual and first two frozen N770
Euler controls at the identical budget. Reuse suffix decoding per a: b affects
only the first command. No substantial solver is needed. Stop actual fitting
if either recovery fails. Check the reduction against direct decoding.

Recovery: first minimum-support key by (a,b), chosen without true input labels.
Freeze the bijective input renaming from training against source commands;
predict all 210 reserved outputs from the withheld source commands, carrying
state. No held-out selection. Source alphabet coverage is checked, not forced.
Actual reserved ciphertext is not evaluated. All target data were previously
exposed; this is retrospective calibration, not blind discovery.

Validation: independent explicit 84-position permutations, inverse roundtrips,
all first-command b reductions and every census count; planted predictions;
equal-input equivariance between different states; p=0 immediately returns the
previous emitted tile, whereas p=1..82 universally forbids output doubles.
Record exact corpus/control/code/key hashes and zero-based, header-inclusive,
half-open coordinates. Ledger registration and baseline verification afterward.

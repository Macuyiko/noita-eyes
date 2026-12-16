# N444. Exact extra-swap budget on the W4/E5 bridge

The seven-read bridge was split into exactly six and exactly
seven extra swap occurrences. Its bounded model keeps both
raw boundary maps, a shared key, two hidden slots, the named
hidden slot, all 15 forced moved slots, and the 20-slot
footprint. It allows independent starting decks.

The six-swap branch is UNSAT after about 49 seconds. The
seven-swap branch returns UNKNOWN at 60 seconds. Since the
raw footprint proof already excludes fewer than six, all
seven reads must use an extra swap in any completion with
this model. This does not establish that seven are sufficient.

The independent checker verifies the scope, the absence of
internal equality-group ties and the planted physical fixture.
The UNSAT status is from Z3; no independent UNSAT proof
object is supplied. Full 1036 exposed cells loaded, raw0
external. No bridge key or plaintext.

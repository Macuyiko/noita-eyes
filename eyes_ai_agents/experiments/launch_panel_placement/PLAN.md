# Launch panel placement

Use the verified launch prefix from N524 and the known N525 constructor
entry. Scan executable sections for direct E8/E9 references. At a unique
hit, take the closest standard prologue within 2048 bytes and bounded CFG
using the unchanged N229 traversal. Compare the reached instruction forms
and branch topology against the current placement caller. Check source
bytes and the parity, loop and callsite pins. If the caller aligns, read
only the previously known background string and placement scalars.
No runtime or key fit. Same exposed 1,036-cell corpus.

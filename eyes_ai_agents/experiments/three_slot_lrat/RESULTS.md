# Verified exclusion of the three-parent tail-tail path

The full E2 body with all 30 H1 ties is UNSAT for the fixed
83-card three-parent tail-tail path. The certified input is the
unchanged N987 PaInleSS target, with 1,591,845 clauses and 163,084
variables, arbitrary entry deck, and at most 38 unnamed leaves.
This excludes just the tail-tail path under the stated premises.

An initial direct LRAT solve exceeded 150 s writing via the
Windows bind mount. A staging setup with a stray command token
exited before solving. After correcting it, the same formula,
engine and proof format ran on the container's Linux filesystem.
CaDiCaL produced a 548,872,167-byte binary LRAT trace. The independent
lrat-trim checker verified it in 2.42 s, with the solve, check and
export together taking 90.73 s. The exported trace matched the
container hash and verified again, in 2.44 s, against the archived
formula. All inputs and logs are hash-pinned.

The same checker accepts a genuine tiny proof and rejects it
against a satisfiable formula. Both native SAT controls pass
direct clause checks. The full pinned plant's physical replay
was checked in N987. The checker source is pinned at
b30f400f4ee5c32b77ee566a7c006081b521534f. The solver is CaDiCaL
1.9.1 from the immutable N859 image. [LRAT checker source](https://github.com/arminbiere/lrat-trim/tree/b30f400f4ee5c32b77ee566a7c006081b521534f)

The complete 1,036-cell canonical corpus and trial order were
exposed. E2 coordinates are raw, zero-based, header-inclusive and
half-open. Body [3:118) and proposed input windows [41:71) against
[76:106). No other topology, shared starting deck, or historical
plaintext claim.

# Extend the fork to the shared body reset

The unrestricted fork phase saturated N1181's 81 first-label possibilities.
New question, frozen after that result: require an actual common starting
deck at raw 1 reaching the fork through W4/E5[1:21), while preserving the
same inserted cell and E5 continuation. Reuse only the physically live
histories from the first phase (include any capped/unknown IDs). Never pin
a fitted fork deck. From the fork walk backwards: a normal read must be at
post-move slot A^-1(1..36)=47..82; a trigger card must be at G^-1(0)=41.
Apply exact backward updates and choose between the next prefix or forward
read using current domains only. Start with one-card domains from all 20
opening cells. Keep one global disjoint packing at the leaf. Generate
positive common openings by *backwards* drawing 20 legal post-move slots
for the original plant fork deck, reconstructing a physical initial deck;
this changes no existing ciphertext in the bridge. Same global rename.
Primary outcome = physically witnessed first partner values versus 81,
or an exhaustive local contradiction. Save one key per witnessed output
and physically replay the entire common prefix + private and left arms +
extension. For the already-completed unconstrained fork, rerun exactly
its right phase to archive one witness per partner too. Budget 4096 nodes
per tape, 240 s per dataset, one 65536-node continuation on unknowns only
if search reached full replay in some case. Remaining caps are UNKNOWN.
No W4[68:101) input to either solver. Freeze supports before scoring.

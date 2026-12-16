# Bounded consumer lookup for the actual63-character literal

Source lead N261, not a key assumption. Reopen its exact release/development
literal offsets, map to32bit PE virtual addresses, enumerate ALL exact4byte
pointer occurrences. Inspect at most16references perimage, explicitly record
uninspected excess. Data-pointer occurrences are not automatically instructions.

For executable references find the nearest strict55 8B ECprologue within512
preceding bytes. Trace a bounded CFG (<=256instructions/1024bytes fromentry)
including direct conditional/unconditional branches, stoppingreturns/int3;
record calls without following callees. Unknown/outside/indirect edges stay
unresolved. Verify reference is an actual immediate/displacement operand field
and entry-reachable in that bounded graph; include indexed memory operands.
If the entry/ref can't be validated, reportUNKNOWN, not consumer absence.
No growing the call graph, keywords, ciphertext key fit or new table search.

Calibration before target: encoded32bitmov-immediate and indexed-memory
reference fixtures correctly bind the pointer field; PE file/VA roundtrips.
Independent checker validates cached bytes, instruction-field arithmetic,
source selection/hash bounds and all pointer inventory. Same Capstone decoder
is shared; manual consumer interpretation is not a formal machine proof.

Both executables retain N261hashes, <=256MiBeach. Save bounded CFG bytes,
addresses and unresolved edges. All source read-only/no game/foreigncode
execution/save/settings edits. Full1036solecorpus hash/count checked butUNUSED.
No generalcipher/characteralphabet exclusion or invented consumer name.

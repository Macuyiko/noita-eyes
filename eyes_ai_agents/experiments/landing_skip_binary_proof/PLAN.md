# Binary check of the archived H1 cap-ten proof

Use the unchanged N955 formula and proof bytes. Convert ASCII
DRAT to the pinned checker's binary format, retaining every
literal, addition, deletion and clause order. Independently
decode and compare the result to all original records. Use
the same pinned drat-trim checker in binary, deletion-aware,
RUP-only mode. Suppress deletion warnings. Check at most
240 verifier seconds plus a 20-second external guard.
Archive hashes, command, terminal status and logs. No solver
rerun, proof edits or change to any model assumptions.

If verified, combine the proof with N955's three other
cap-ten certificates. If the checker times out or reports
an error, leave the H1 exclusion uncertified. This is an
artifact verification step on the previously audited
1,036-cell formula with 93 proposed input matches.

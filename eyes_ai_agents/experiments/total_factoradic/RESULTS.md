# N100: totality under the 83-state design requirement

The unchanged N99 interpretation has 60 operator classes. Requiring every
character in a key's image to be encodable from every state 0..82 gives an exact
finite test: for each character, its classes' available-state sets must cover
all 83 states. This ensures arbitrary-word encoding by induction. Totality is a
new design hypothesis, not an observation about the historical encoder.

Three classes (IDs 1,4,5, not plaintext letters) individually cover all states.
There are 1,007 covering pairs. The predeclared single lexicographic greedy pass
found 19 disjoint pairs after reserving the three universal singletons. All four
planned alphabet sizes, 26/27/29/30, remain UNKNOWN_CONSTRUCTION. This does not
establish a maximum or exclude any of these sizes.

All 608 previously fitted restart keys and eight known benchmark source keys
fail this additional totality requirement. The four selected actual maps have
113/122/102/119 unavailable state-character combinations respectively. Their
finite-message decoding is not logically refuted: a partial encoder may never
need those combinations. N99's positive calibration used 120 possible states;
its scope and its no-coherent-plaintext result remain unchanged.

The original producer stopped before report output because its negative guard
assumed a planned construction existed. The preserved recorder repair repeats
the same deterministic graph calculation and completes the previously unrun key
diagnostics. A constant one-character map serves only as a validator fixture.
See FAILURES.md. The original checker independently reproduced coverage and all
616 diagnostics. Its empty-pool assertion was tautological; a preserved-code
supplement now exercises the actual encoder's rejection and records that defect.

Commands: `uv run --no-project python -X utf8 -B` followed by
`experiments/total_factoradic/record_completed.py`, `check.py`, and
`check_empty_pool.py` (write-once artifacts; do not blindly rerun).
Report SHA256: 82375ee6804688df80c096ce5aace1d562d6d62c7a40aef6b681538c5084abb3.
Checker SHA256: 440039665cad9e44ec0bfafe042de9063204dc5a7adc3649a57dc9288b5bce0a.
Supplement binds its own and prior artifact hashes in results/empty_pool_audit.json.
The report binds protocol, producer, recorder, N98 kernel, N99 index and keys.
Corpus SHA256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
full 1036 retained. Coordinates remain zero-based, header-inclusive, half-open;
state ranks and abstract color IDs are separate coordinates. No language fits,
key reselection, new plaintext, or solution claim.

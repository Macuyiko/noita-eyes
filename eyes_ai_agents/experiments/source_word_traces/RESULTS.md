# Repeated-word trace filtering of every P-family source assignment

This applies N236's exact entry-inclusive word invariant to proposed source
passages, without fitting an initial deck or character permutations. The model
is an ordinary fixed-position-permutation/emit-top cipher, external first-cell
metadata, common body reset, and distinct operation heads for the prefix test.
Same plaintext operation words must have the same equality pattern on entry
top and all emitted tops, regardless of the two deck states. First pattern
failure forbids that plaintext word at the corresponding pair of starts.

All internal body starts were checked, with no selected word-length cap. Only
E1,W1,E2 are evaluated in this phase; other six bodies explicitly unused. Source
prefixes are all15/31 P24 forks from N250, with every eligible complete source
occurrence and every distinct-next-character assignment considered.

| Source normalization | Unique source starts per P panel | Self survivors E1/W1/E2 | Cross-pair checks | Surviving triples |
|---|---:|---|---:|---:|
| Finnish letters only | 69 | 39 / 37 / 39 | 79 | 5 |
| Same letters plus spaces | 124 | 81 / 75 / 68 | 195 | 10 |

Post-self Cartesian counts455/748, including assignments failing the required
distinct next characters. All candidates exhausted; neither1million budget
hit. Surviving triples meet only necessary constraints, not a complete deck key
or a nine-panel source claim. N250 already rules out a complete letters-only
assignment under its prefix model; these P-only survivors do not undo that.

Post-evaluation diagnostic join of the saved survivors with N250's full Q-prefix
candidates leaves only three space-preserving P triples that share the required
root2 and differ at the third character. One begins ` kuningas puolisoinensa `;
the other two begin `i mä ihana lintu pikii s`. This is a join of two necessary
conditions, not an additional fit or plaintext identification. Testing the
remaining six bodies requires a separately frozen continuation.

Coordinates: body index t corresponds to raw t+1; word source[s+t:s+t+k]
corresponds to full-raw entry-inclusive trace[t:t+k+1]. All zero-based and
half-open. Source offsets reference the unchanged normalized full Grimm book.
All1036 corpus loaded, P bodies explicitly selected, all target/source exposed.

Before actual matching, fresh supplied83-card keys with26distinct non-top
operation heads and seed251001 generate three shape-matched passages. The
known source assignment survives the same full search. A two-cycle repeated
word fixture passes; its damaged trace fails. These are physical mechanics
checks, not blind-key recovery or statistical controls. Full keys retained.

Independent checker regenerates trace first-failures with previous-occurrence
signatures instead of producer bidirectional label maps. It independently
reconstructs the complete source P24 universe, every candidate and triple,
all recorded pair conflicts, supplied physical fixtures and current hashes.
Fresh auditPASS. No search budget/model/source altered after evaluation.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/source_word_traces/run.py
uv.exe run --no-project python -X utf8 -B experiments/source_word_traces/check.py
```
Result SHA256d50f5724498b925d8605601c47d2e2add260bc8a3e7aff4ab9ea349c19fa1d27.
All other exact source/input/key/code/plan hashes and coordinates in result.json
and audit.json. No recovered key, language, mechanism or plaintext.

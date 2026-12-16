# Fixed 81-symbol ternary Morse readout fails

Reserving the rare pair 0/27 leaves 81 symbols, equal to 3^4. This retrospective
arithmetic observation motivated one concrete hypothesis, not an established
control alphabet. The plan and producer existed before this completion turn;
the already-written result was checked rather than rerun or retuned.

Sort the remaining raw values, assign indices 0..80, expand each index into
four most-significant-first ternary digits, and map the three digits bijectively
to dot, dash and letter gap. Both 0 and 27 mark word boundaries. Repeated gaps
are permitted. The unchanged ITU catalog contains 57 entries/55 distinct signals,
including digits, punctuation and operating signals. No language score or
26-letter restriction is used. The plan specifies the exact gap semantics.

All six trit assignments, with the first raw cell either ordinary or ignored,
give twelve global configurations and 108 panel checks. **Zero panel checks
pass**, hence zero global survivors. Each fails at an unlisted Morse signal;
the first failing signal and expanded-event/raw intervals are retained in
result.json. This is an exact grammar failure under the frozen readout, not
a heuristic inability to find a key.

All twelve synthetic THE EYES 83 fixtures recover correctly; twelve nine-dot
negative checks reject. An independent checker uses direct ternary powers
instead of repeated division and regex tokenization instead of an accumulator.
It reproduces all 108 outcomes and failure coordinates and checks all 81 payload
roundtrips and input/key/code/plan/catalog hashes. These are mechanical recovery
checks, not a statistical null or unseen-message prediction. All target data
were previously exposed; there is no significance claim or held-out discovery.

The sole full corpus is loaded: 1036 raw cells. The ignored-first-cell variant
explicitly models 1027 cells. Coordinates are zero-based, header-inclusive,
half-open raw intervals; expanded-event positions are separately named and a
boundary contributes one event. No panels are joined or circularly reordered.

This rejects only this sorted-index, four-trit, fixed-Morse framing. Arbitrary
81-entry codebooks, other ternary constructions and other roles for the rare
symbols remain untested. No new mapping or padding variants were searched
after failure. No key, plaintext, language or solution is established.

Verification: `uv run --no-project python -B experiments/rare_pair_ternary_morse/check.py`.
Result SHA-256: `9e81481e7e6b492da520fab866c639cba4acdded091fe5f64b6db2d16aca687a`.
Checker SHA-256: `4ea82610c8d30f602feebb448fceac6144f2da9d1d7d6da5cd05f2d925dc09e9`.
Exact corpus, plan, producer, catalog and fixture hashes are in result.json;
the checker receipt is check.json.

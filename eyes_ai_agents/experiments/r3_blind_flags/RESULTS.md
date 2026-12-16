# A supplied root leaves substantial trigger-schedule ambiguity

Neither fixed-root solver recovered a full physical key when the trigger
flags were hidden. Both use the two physical controls from N1177, but see
only the starting deck, width, stride, landing and 795 training ciphertext
cells. W4 and E5 are held back for a frozen candidate. The Eyes were loaded
for the corpus layout and no historical root or flags were supplied.

| Control | Lazy solver, maximum of 795 training cells read by one map | First post-trigger frame compiled up front |
|---|---:|---:|
| Width 27, stride 29 | 314, 48-round cap | 297, native `UNKNOWN` after 35 SAT rounds |
| Width 37, stride 37 | 169, 48-round cap | 149, native `UNKNOWN` after 41 SAT rounds |

The read count sums the physically decodable prefix of each panel for the
same candidate map. A candidate's SAT guess for the flags can differ from
physical decoding, so the run learns constraints at the earliest mismatch.
Each guarded constraint defines a real observed card's slot in the
hypothetical history before requiring a legal read. The two versions used
one persistent CryptoMiniSat instance per control with 16 workers. The lazy
run hit its round cap in 57.65 and 79.47 seconds. The prefilled run reached
conflict search and ended with native caps in 84.90 and 114.34 seconds
including encoding and serialization. No reserve forecast was selected.

## Exact second-trigger projection

Before the first trigger, the supplied root determines every head. After
that trigger and through the next one, every read restricts one row of the
same positional map. This gives a finite exact test for possible second
trigger positions per panel. A position is retained only if one map works
for all seven panels through their respective second triggers. The test
also handles a panel with no second trigger by requiring its entire tail
to remain ordinary.

| Control | Individually viable positions | Positions compatible with one common map | Range per panel | Best map agreement with the generating key |
|---|---:|---:|---:|---:|
| Width 27 | 183 | 173 | 13–42 | 9 of 83 rows |
| Width 37 | 271 | 258 | 16–69 | 8 of 83 rows |

The support count is per-panel. Individual choices need not all coexist in
one schedule. The test verified every supported position by physical
replay, including all fourteen generating second triggers. All 454
candidate queries completed and 23 were rejected. The recorded witnesses
were selected without reference to the generating map. Their poor row
agreement measures these witnesses and does not exclude closer maps among
other solutions of the same projection. Knowing the root supplies little
second-trigger information even with stride and landing known on these
fixtures. This helps explain why the good known-flag result does not carry
over directly when flags are hidden.

The [independent audit](audit.json) checked 10,211 activated guarded reads,
replayed every candidate's physical training prefixes and all 431
second-position witnesses, and exhausted 192 miniature maps per test.
The tests preserve the full layout of the exposed 1,036-symbol corpus.
Raw zero is external and raw indices are zero-based. No historical key
or plaintext is established.

Run `lazy.py`, `front.py`, `second.py` and `audit.py` with
`uv run --no-project --with pycryptosat==5.18.0 python -B` from this directory.
The [lazy plan](PLAN.md), [prefilled plan](FRONT_PLAN.md) and [second-trigger plan](SECOND_PLAN.md)
record the scopes. The receipts pin the code, solver logs, input hashes and
CNF bytes.

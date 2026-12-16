# N111: finite seeded-deck joint language recovery failed calibration

Both first English-space plants fail the frozen recovery gate. No Noita/control
fit was admitted; six other planted language cases and68actual/control cases
remain UNRUN, not excluded. Every performed schedule completed normally.

| Plant | Correct prefix /679 | Correct suffix /348 | Selected seed/orientation | True seed/orientation |
|---|---:|---:|---|---|
| 0 | 41 | 24 | 3734/0 | 23805/0 |
| 1 | 38 | 18 | 21815/1 | 53561/1 |

This tests a NEWconditional model, not an established Petri/Noita pipeline:
adapt the N109 draw primitive to83distinct labels, seeds1..65535 and two output
orders, then shared move-to-front with a82rank homophonic map. Treat full[0:1)
as unmodeled metadata and reset before each body. The source program itself
simulates11binary cards with clock seeds and interleaved dice; the new seed
range, deck, reset, update and map are assumptions. User-supplied secret ownership
context does not establish any of them. N07/N08/N13failed scopes are unchanged.

Each fit performed4restarts x4warm-map anneals of250000proposals and16complete
conditional seed scans. Prefix-valid candidate counts121569/114743; invalid
rank0openings are explicitly outside this model, with every1036corpus cell
retained and body extraction named. Twofits total8million letter proposals and
3,780,992conditional candidate evaluations. Process elapsed12.315/12.424s, exit0/reaped, no600/
660timeout. The conditional scans do not make joint fitting globally optimal.

Post-freeze scalar scoring shows the known true keys are much better than the
selected keys on both splits: true prefix scores-993.912/-966.130 versus selected
-2130.474/-2143.575. This demonstrates missed known better solutions in these
examples, not that the objective always identifies truth. Source plaintext,
source seed/orientation and homophone map were never worker inputs.

Codec checks compare every65535seed permutation against independent integer-
modular PM math, both orientations,41140complete tiny endpoint traces, and70863
literal full-size synthetic rank cells. No source code was executed/imported.
Numerical preflight passes128warm-map/delta/cache/full-small-scan cases and two
actual malformed worker inputs. The independent auditor imports no fitter or
codec: it regenerates all8plants/8216bodycells, all65535decks, both COMPLETE
candidate code tables using vectorized removal counts, all64retained phase-key
scores via separate scalarCounterLM,32saved vector first-argmax selections,
8256deterministic scalar scan samples, source/input/model/runtime/key/process
bindings and three damaged artifacts. It does not independently recompute every
full scan score or rejected anneal proposal. Key hashes are in the audit.

The17bit initial-key prior plus82log2(alphabet size)map bits omits code, header/
numeric-order, search selection and LM costs; no compression/authorship win.
All target data previously exposed; unrun suffix/control evaluation is not a
blind discovery. No actual plaintext, seed, language or mechanism recovered.

Commands: `uv run --no-project --with numpy==2.2.6 --with numba==0.61.2 python
-X utf8 -B` with codec_preflight.py, prepare.py, preflight.py, run.py; bootstrap.py
derives named local numerical helpers first. check.py requires NumPy only.
Write-once artifacts; do not blindly rerun. Full1036 corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Body full[1:n)1027; training full[1:floor(2*n/3))679; suffix348, zero-based/
header-inclusive/half-open. Findex=rank-1. Index SHA256
a55ffa7b25d9dbb05ed6d8e6fe0220917f47f5e796bf5c6c1ad396470207f690.
Checker SHA25687239ff5ce529778ac9e925197820cba1264f04d78194eb58dee0be3e30ef3e9.

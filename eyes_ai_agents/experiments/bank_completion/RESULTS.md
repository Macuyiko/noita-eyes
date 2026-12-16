# N85: supplied-center and supplied-bank completion diagnostic

The original-key completion gates both failed. Seven of eight native fits
returned UNKNOWN within the frozen 600-second wall limit; one returned a
mechanically compatible key that differs from the planted original. These
are four previously exposed synthetic fixtures, not actual Noita key fits.

| Fixture | Center supplied | Center and bank membership supplied |
|---|---|---|
| N80 plant 0 | UNKNOWN | UNKNOWN |
| N81 plant 1 | UNKNOWN | Compatible, original-order gate failed |
| N81 plant 2 | UNKNOWN | UNKNOWN |
| N81 plant 3 | UNKNOWN | UNKNOWN |

Each worker used the original cap-26, insertion-slot-forbidden model and the
same training prefixes. N80 has 688 training/348 reserved cells; each N81 has
946/90 and 99 supplied selector equalities that are true only in these plants.
All prefixes cover 83 labels. Supplied information was strictly the center
label, or center plus canonical bank membership; within-bank order, active
slots, plaintext and reserved suffixes were absent from worker inputs.

The one candidate (N81 plant 1/HB) finished in 329.337750 process seconds.
It swaps initial deck positions 77 and 78, retaining depth 34 and the original
26-slot active set. It decodes 937/946 training slots and all 90/90 reserved
slots identically to the original and supports all 1,036 raw cells. This is
compatibility, not original-key recovery. The original gate is unchanged.

[The ambiguity certificate](AMBIGUITY.md) explains why the two initial decks
coalesce after the first selected swapped card in every panel. The nine
changed cells are all in training. A future continuation after coalescence
cannot distinguish the initial decks. The idealized IID/component-copy
likelihood comparison explicitly does not condition on the private fixed
plant-generation PRNG seed. No claim about Noita plaintext follows.

All eight processes exited normally and were reaped; the seven UNKNOWN
process times ranged from 602.535376 to 604.938297 seconds. Native wall time
and startup/serialization differ. These historical comparisons are not a
matched causal speed experiment. No aggregate deterministic-time ceiling is
claimed: this protocol deliberately uses wall time and one native worker.

Verification: 64 exhaustive tiny conditional cases and eight fully fixed
truth-key replays passed. The latter are checks, not recovery. Owned CPU-spin
root/leaf process trees were killed and reaped in separate watchdog checks.
The independent checker imports no model or producer and validates sources,
inputs, physical traces, native artifacts, evaluation gates, two damaged
payloads, and the adjacent-swap certificate. It does not prove native global
search correctness. The repaired preflight import collision is retained in
[FAILURES.md](FAILURES.md); it occurred before any native fit.

Reproduce checks with `uv run --no-project python -X utf8 -B
experiments/bank_completion/check.py`. Results and exact hashes are in
`results/index.json`, `results/bindings.json`, each result, and
`results/ambiguity.json`. Index SHA256:
`2a27a1632760bd09968fc1afaa156d7dc3d6e2697d45d86928f02ca906ae2ea7`.
Checker SHA256:
`1c53d1f17e68e05c3453a4fad6bd47ef2cb86e40409bd62443a900e016259c3b`.

Actual full corpus integrity remains SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`;
all coordinates are zero-based, header-inclusive, half-open. No actual target,
control, letter, or meaning fit was performed. UNKNOWN is not an exclusion.
The puzzle is unsolved.

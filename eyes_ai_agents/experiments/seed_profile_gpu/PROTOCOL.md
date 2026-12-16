# N113 data-fit freeze, after random-data correctness/cost phase

This file precedes generation and all language fits. Read N07/08/13/14/111/112.
N111 failed unknown-key recovery; N113 is a different inference method, not a
successful reinterpretation of that failure. Cipher remains UNSOLVED.

MODEL: exactly N111's conditional PM16807/Schrage83draw initial deck, seed1..65535,
both draw order and reversal (candidate id=2*(seed-1)+orientation). Initial labels
0..82; binary64 scale4.656612875e-10; swaplast/pop draw; no other RNG calls. Reset
before each body's first card; full[0] retained as unmodeled metadata. Emit card
at rank p>=1 then move to front. Shared F:{1..82}->character; worker class=p-1.
The secret ownership attribution and public11card/dice program DO NOT establish
this model, seed interval, numeric label order, reset or homophone assumptions.
Repeated raw rank=distinct intervening labels; first raw rank depends on initial
position minus earlier-seen initial positions. Rank0 openings invalidate candidate
under this model; preserve/report all other679training cells for every candidate.

INFERENCE: benchmark.json selects 2 independent restarts*50000proposals for EVERY
prefix-valid candidate. No true seed/map injection. Initial maps independent
resource-unigram draws; separate nonzero xorshift32 proposal state per candidate.
Each proposal always consumes4draws: first=r1%82; reassign if r2%10<8 with
new=r3%A, otherwise swap second=r3%82; accept U=(r4+.5)/2^32. A no-op consumes
draws/budget. Temperature15*exp(log(.5/15)*step/(steps-1)). No fastmath/FMA.
CPU full rescoring of EACH best-map profile determines ranking, never accumulated
delta alone. Keep per-candidate best from both restarts (earlier on exact tie).
Top256 by descending fresh training score then ascending candidate id. Refine each
with8*250000proposals: restart0 warm from its screen map,7 independent unigram
starts. Final highest fresh training score wins, tie candidate id then restart.
Same budget/selection for every plant/target/control. Save ALL screen profile maps
and full scores, pool indices, refinement maps/scores, seeds, hashes, events.
One GPU fit at a time; <=1000proposal launches. Worker1200wall checked between
chunks, parent1500owned-process-tree termination/reap. UNKNOWN/failure is not an
exclusion. No increase/retry/retuning from recovery or target results.

CALIBRATION: same frozen N06/N99 English/Finnish spaces/letters models, unchanged
byte-pinned N111npz/json. Same normalized Holmes/Aho resources and prior model
sanity checks; resource/prose family already exposed.8new N113domain-separated
private deck/map/carrier seeds,2per mode; no retries/coverage conditioning. Use
1027body chars beginning at 1/4 and3/4 of the AVAILABLE final20% start-position
interval: offset=floor((tail_length-1027)*numerator/4). Preflight all8lengths
BEFORE fitting. Allocate82rank labels by plaintext frequencies: one per observed
char then greedy frequency/(pool+1), pool<=occurrences; shuffle labels and choose
uniform rank from each requested character's pool. Headers retained unchanged.
Known plants decode literally through their private decks; source not passed to
worker. New seeds/carriers, not a new blind prose/language-model corpus.

FALSIFIER/GATES: FIRST2 English-space plants both need >=90%characters correct on
679prefix AND348suffix plus suffixscore>best constant-character baseline. If
either fails, remaining6plants and68target/controlfits UNRUN. If both pass,
remaining6plants; admit a mode only if both recover and existing sanity checks
pass. Exact deck identity reported but not necessary if plaintext recovered.
After selection freeze deck/map, decode all1027body symbols, with no suffix
fitting/respacing/manual corrections. Full1036raw source always retained.

EVALUATION: sole actual data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Nine panels canonical order/lengths. Train full[1:floor(2*n/3)) ->679; evaluate
remaining348. All actual previously inspected: retrospective, not untouched.
Only admitted modes fit actual and same16N98global raw bijections that fix headers
and66/5 and preserve entire equality/motif contexts. Numeric seed-family base
stays0..82; tests that numeric prior, not generic raw repetition. Equal selection
budget per control. Report whole readings, all admitted modes, control suffix
ranges/count>=actual, and max-over-admitted-mode constant-score margins; do not
count overlapping windows as replications or selected scores as global p-values.

AUDIT/RECOVERY CHECK: phaseA already checked26624CPU full-rescore proposal traces,
all accept/reject categories, CSR memberships, counts/caches/RNG/fresh and warm
restarts,512steps split127/257/128; max difference5.46e-12. Random-data benchmark
4096x1000 in0.0062114s chose50000 before language results. Performed data fits
add independent literal deck sample checks of new tables, source roundtrips,
CPU fresh-score audits for every saved screen/refinement map, stable top256 and
winner selection, input/source/model/code binding, suffix and constant-baseline
recalculation and owned-process budgets. This does not certify global optimality
or reexecute every rejected full-size proposal. Validate checker with damaged
artifacts; report exact coverage. Any kernel/score/control changes need separate
record, not rewriting results. Keycost17+82log2(A) plus model/LM/search choices;
no authorship/compression win assumed. Positions zero-based/header-inclusive,
half-open; body b=full b+1. Add ledger and run baseline verify afterward.

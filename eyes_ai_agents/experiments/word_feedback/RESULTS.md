# Whole-word feedback inference stopped at the memory budget

No key or plaintext recovered. All three exploratory unknown-key profiles
terminated at the fixed parent memory ceiling, with no incumbent. This is
UNKNOWN, not an exclusion of a cipher, language or vocabulary conjunction.

| Profile | Terminal status | Process seconds | Sampled private commit at limit |
|---|---|---:|---:|
| Fresh diagnostic | UNKNOWN_MEMORY_LIMIT | 47.409 | 2186543104 bytes |
| Eyes | UNKNOWN_MEMORY_LIMIT | 47.206 | 2204377088 bytes |
| Structural control | UNKNOWN_MEMORY_LIMIT | 46.808 | 2167586816 bytes |

All processes were terminated and reaped, exit code 1. The configured threshold
was 2147483648 bytes (2 GiB), sampled every approximately 0.2 seconds, allowing
overshoot. Values are sampled observations, not exact peaks. Native90s and
parent150s time limits did not fire. Solver search/branch/conflict counters
are unavailable after termination, not zero. No claim about the internal stage
or particular constraint responsible for memory growth is made.

## New inference information

N55's character-scored beam discarded true diagnostic prefixes after only
three or four characters. This test used a complete finite vocabulary constraint
without language-score beam pruning. It was not a larger N55 beam or a larger
N340 sparse-support budget.

Hypothesis: q(current)-q(previous)=s(character) mod83, q an arbitrary permutation,
s an injective nonzero37-character assignment (lowercase letters, digits,
space), visible IV at raw0. Shared key, q0=0/q1=1 gauge, no plaintext alignment
assumptions. Whole-word recognizers additionally require each fitted panel to
start at a word boundary and be a prefix of a sequence of vocabulary words
separated by single spaces. Endpoints may cut words; leading partial words
and leading spaces are not allowed.

The vocabulary contains all 7885 normalized words from the cached Holmes text,
including its reserve vocabulary. Its minimized finite recognizer has5852states
and12071transitions. This deliberately limited word hypothesis does not cover
all English; an eventual UNSAT would concern only this full conjunction.
It is not an established Eyes construction or evidence for English plaintext.

The fresh diagnostic uses independent word-aligned passages in the source's
last20percent, an unfiltered fresh random83permutation,37increments and nine
visible IVs (seed343001). All83cipher labels appear in its prefixes. Source and
vocabulary had been exposed previously; no source/vocabulary blindness claimed.
The worker receives prefixes and recognizer only, not truth, offsets or reserve.

Exactly three unknown-key jobs were attempted regardless of diagnostic outcome,
as prospectively exploratory. CP-SAT9.15.6755, one worker, seed343, no hints or
objective, first feasible witness only. Each directed cipher edge shares a
character variable; positional recognizers supply word-order information.
The N242 control preserves counts, bigrams and repeated-fourgram multiplicities,
not longer order. Actual/control edge sets coincide, but ordered prefix inputs
and model bytes differ. This makes the formulation different from N340's
byte-identical edge-only jobs; it does not prove model inequivalence or supply
target evidence. Both fits ended UNKNOWN.

Full sole data/corpus.json remains1036cells. Fit raw[1:floor(2n/3)) is679cells;
348reserve cells would be decoded only after a complete key freeze. None was
decoded here. Raw zero-based/header-inclusive/half-open coordinates. All target
data previously exposed; retrospective, not blind evaluation. No fitting length,
vocabulary, framing, model, solver or limit changed after the unknown-key jobs.

## Mechanics and implementation corrections

All240tiny prime5/7 known-key recognizer cases matched direct word acceptance.
All vocabulary words and strict prefixes plus256seeded language checks passed.
With the actual fresh83key supplied, all679diagnostic prefix cells passed:
native OPTIMAL in0.379448seconds, total process2.221248seconds. This confirms
mechanics with a supplied key, not unknown-key recovery.

Before those solver checks and all unknown-key jobs, the safety preflight failed:
uv's virtual-environment Python executable launched another interpreter, so the
monitor watched the small launcher instead of the actual worker. The first
assertion lacked per-probe receipts; a receipt-only rerun exposed the problem.
Original wrappers and failed records are retained. Tiny probe children were
confirmed gone after their finite ten-second lifetimes. The corrected wrapper
starts the base interpreter directly with the parent's site-packages available
to the child. Original time/memory probes then passed. Worker PID/executable
receipts verify the monitored process is the solver process.

The first fixed-key worker also failed before solver entry because the installed
pybind model object lacks SerializeToString. Switching artifact export to the
installed export_to_file API fixed that serialization error; model and budgets
were unchanged. Original worker, traceback and failed receipt are retained.
The entire preflight was rerun. PREFLIGHT_NOTE.md records chronology and limits;
neither initial failure is represented as an original success or cipher result.

The independent checker reconstructs the finite residual word language from
the stored DAG and compares it with the source vocabulary, regenerates source
normalization/keys/IVs/passages, checks direct decoding, tiny acceptance records,
fixed-key replay, all job/model/input hashes, PID-matched process receipts and
terminal outcomes. It passes. No unknown-key witness, UNSAT proof certificate
or solver-search replay exists. Earlier unrelated experiments are not reaudited.

Result SHA-256:
042376d7df14ca5199f6ded633481ec706c670f797c73918ea715dfaf304b3df

Resource SHA-256:
c90534ae6da35a2caf075dc34964066d788a1f5fefb18988b187a43cd7e26000

Exact code, corpus, key, input, formula and historical-failure hashes are in
result.json, truth.json and check.json. Recheck with:

    uv run --no-project python -X utf8 -B experiments/word_feedback/check.py

This formulation is parked. Raising memory/time or pruning the vocabulary after
failure is not an automatic next step. The overall puzzle remains unsolved.

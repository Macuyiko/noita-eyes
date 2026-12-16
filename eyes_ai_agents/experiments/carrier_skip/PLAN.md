# PM carrier with selected output skips

New model, not a continuation of the shelved deck solver. Source motivation:
N109's inspected developer random.cpp/random.h implement PM16807 modulo
2147483647 and output double(state*4.656612875e-10). Inclusive Random(0,82)
truncates83 times that value. This source does NOT establish use by the Eyes.

Freeze production state s in1..2147483646; next=(16807*s)mod2147483647.
Output digit=floor(83*(double(s)*double(4.656612875e-10))), preserving the two
multiplications. Starting after the first emitted value, advance the carrier.
Ignore draws equal to the PREVIOUS EMITTED value; count all other draws as
eligible. A plaintext unit chooses eligible ordinal1..30, emits that digit,
and retains its generator state. No additional reset, key permutation, numeric
shift, starting phase or plaintext alphabet is fitted. The skip/repeat policy
and cap30 are explicit hypotheses; cap30 is a superset of smaller ordinal sets.

Search every possible post-first-emission state whose digit equals firstcell.
These contiguous bins partition the normal positive PM cycle, so this covers
every normal initial state/first skip without restricting the first skip. One
E1 incompatibility is sufficient to reject this model for allnine messages,
even if panels have independent initial states. The absorbing modulus state,
other generators/scaling/ordering, raw-draw skip policies and larger caps are
outside scope. No first-cell omission or different first-symbol framing.

Budget per job:60 seconds inside search,75 seconds supervising process; at most
100million DFS nodes and3billion raw transitions. Enumerate all paths for first
66 full E1 values (0:66), stop UNKNOWN if any quota/storage cap128 witnesses is
hit. No early failure counts as exclusion. No resampling or retry after full
fits. Before full searches, use <=16 tiny cases on modulus127/multiplier3/
alphabet5/cap3, compared to independent exhaustive state-set propagation; also
compare 1000 production transitions to source Schrage and output-bin boundaries.

Recovery gate: two fresh99-cell planted carriers, seeds221001/221002 for Python
key/ordinal generation. Worker gets ONLY the first66 digits, no seed or ordinal
sequence. Freeze first returned witness (ascending roots/DFS ordinal order),
then feed the remaining33 PRIVATE ordinal inputs to predict33 withheld digits.
Both must recover true post-first state and all33 predictions. Otherwise actual
and control jobs UNRUN; no expanded budget. Synthetic steps are not natural text.

Actual: first66 full E1 cells, sole full1036 corpus loaded and hashed. Other
eight panels and E1[66:99] are not used in state selection. Actual data were
previously exposed: this is not a blind split. If no prefix witness and every
root/path was processed, report exact scoped incompatibility. A prefix witness
would only establish compatibility; no plaintext or solution inference. Any
actual continuation check is compatibility, not a forecast without known inputs.

Control: one seeded221101 global bijection of0..82 applied to ALL1036 cells,
preserving counts up to relabeling, all copies, equality patterns and boundaries.
Use its E1[0:66] with IDENTICAL search budget. No significance claim from one
control. All sources inert; experiments remain outside core/old frameworks.
Record exact corpus/source/code/runtime/input/key hashes, coordinate convention
zero-based header-inclusive half-open, terminal statuses, coverage and counters.
Full output must be independently replayed; exclusions also require exact root
bin/coverage accounting, verified tiny exhaustive search and production arithmetic.
Append concise ledger entry; run verify.py before new baseline claims.

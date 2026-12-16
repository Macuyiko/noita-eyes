# N14 — five failed full-key gates; three frozen inputs unavailable

**No mode admitted. No Noita or null-control fitting occurred. The planned
eight-case experiment is incomplete, not eight failed recovery gates.**

N14 keeps N08's cipher model, language score and16-million-proposal per-fit
budget. It changes only the initial-deck proposal neighborhood to include
long transpositions and insertions. The model-conditional crossed-pair identity
in IDENTITY.md and4×512 accepted/rejected mechanics/cache trials pass.

## Completed results

All five completed fits use16 restarts ×1,000,000 proposals and fail the frozen
90% character-recovery requirement in both training and suffix:

| Mode | Plant | Training | Frozen suffix |
|---|---:|---:|---:|
| en_space | 0 |16.4% |16.4% |
| en_space | 1 |12.8% |10.9% |
| en_letters | 0 |4.7% |2.0% |
| en_letters | 1 |5.8% |3.4% |
| fi_space | 0 |8.7% |10.1% |

These are fresh full-length nine-panel synthetic examples, not Noita decodes.
The evidence does not show this optimizer is a successful recovery method or
exclude the underlying cipher/language. N08 and N13 failures remain unchanged.

## Interrupted input design and exact preservation

The runner crashed while generating fi_space plant1, before any fitting of
that case, with `ValueError: max() iterable argument is empty` in the inherited
plant frequency-allocation code. Source-length inspection identifies the cause:

| Mode | Reserved final20% length | Frozen offset | Available of required1,036 |
|---|---:|---:|---:|
| fi_space |31,095 |33,000 |0 |
| fi_letters |26,512 |30,000 |0 |
| fi_letters |26,512 |33,000 |0 |

Fi_space offset30,000 has1,095 remaining characters and supplies its complete
1,036-character plant. Its completed failed fit is valid and preserved.
The three unavailable cases are **unevaluated**, not failed gates or exclusions.
Failing to check frozen passage availability before starting is an input-design
error. No replacement offset, repeated text, truncated plant or larger source
is chosen after evaluation.

The original partial report, runner and preregistration remain byte-for-byte
unchanged. FINALIZATION.md separately declares a no-fit metadata finalization.
It copies every original result entry exactly, marks the three missing cases
UNAVAILABLE_FROZEN_TEXT with passed=null and records zero new fits. The original
partial report's run_status=running is retained as interruption evidence; only
the new finalized report records completion of the metadata audit.

## Independent audit and reproduction

The independent checker imports no optimizer. It regenerates every available
plant, replays all80 completed restart keys with actual card lists, recomputes
scalar language scores, checks selected keys/accuracies/budgets/gate decisions,
verifies the three exact source shortages, and confirms parent fit entries are
unchanged. No real/control fits are present. All corpus positions are zero-based,
header-inclusive, half-open; resource-reserve offsets are separately named.

```text
uv run --no-project --with numba python -B experiments/keyed_rank_macro/test_engine.py
uv run --no-project --with numpy python -B experiments/keyed_rank_macro/finalize.py
uv run --no-project --with numpy python -B experiments/keyed_rank_macro/check.py
```

The original `run.py` is preserved as the executed source; rerunning it repeats
the five fits and reproduces the input-design crash. It is NOT an eight-case
passing command. Finalization/auditing uses the retained report without refits.

- Original interrupted results/keyed_rank_macro.json:
  `f7d08a317413dbf49b3379e8d946696fb877d58d12afce5bdaf69124eddda151`.
- results/keyed_rank_macro_finalized.json:
  `1c5df565df65ea1444c80303b1e0b386d35902568f6ba9c48954f4f941c3e546`.
- results/keyed_rank_macro_audit.json:
  `e46731f81b4181fd59ec7188d0e70527271c3d5d415b9ff66258df0239c8fdae`.

Exact corpus/source/code/protocol/key hashes and macro proposal/acceptance counts
are retained. No historical encryption mechanism, key, meaningful plaintext or
language is recovered. The full puzzle-solving goal remains active and unfinished.

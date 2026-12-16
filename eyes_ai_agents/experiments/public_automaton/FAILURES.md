# Preserved original execution failure

The first `uv run --no-project python -B experiments/public_automaton/run.py`
exited1while reading the acquired UTF-8A01report with Windows' defaultcp1252:
`UnicodeDecodeError: 'charmap' codec can't decode byte 0x9d in position 255`.
Location: `Path.read_text()`for `sources/A01.body`in the published-output parser.

Mechanical/tiny checks and the canonical trace/conditional graph computation
had run in memory. No N60result file, published-output comparison, controls,
plant run or fitted parameter existed. Original source/corpus bytes are unchanged.

Resolution is an explicit UTF-8decode in BOTHlocal report readers. No action,
digit order, seed, phase, alignment, test, control or budget was changed. This
is a diagnostic summary, not a byte-complete copy of the Python traceback.

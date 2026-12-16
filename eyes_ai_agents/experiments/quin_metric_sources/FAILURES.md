# Preserved read-only excerpt-report failure

The first `uv run --no-project python -B experiments/quin_metric_sources/inspect_more.py`
exited 1 while printing the already acquired A03 excerpt. Windows cp1252 cannot
encode U+2264. Acquisition of A01..A05 had already succeeded and their saved
full bodies/receipts are unaffected. A04 code-cell and A05 targeted excerpts
were printed before the failure; the A03 collision passage was not fully printed.
No target calculation or source-execution outcome existed to change.

Resolve by running the SAME unchanged read-only reporter with Python's `-X utf8`.
This changes console encoding only, not source content, queries, acquisitions,
scope, budget or any metric/model parameters. The original command remains a
failed invocation. Future source reporters in this experiment use explicit UTF8.

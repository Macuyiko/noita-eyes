# Pre-fit fixture failure

First command `uv run --no-project python -X utf8 -B
experiments/iv_reserve_exact/run.py` exited1. At original run.py line51,
`next(v for v in bad['nodes'] if v['children'])` raised StopIteration. The
modulus3 fixture has an empty-domain root under the frozen MRV algorithm;
it did not test missing nonempty branch coverage as intended. No source input,
actual/control fit or report was created. All 49 tiny oracle checks preceding
this point had passed; this is not a completed preflight pass.

The original producer is preserved as run_before_fixture_fix.py. The corrected
run retains the old tiny case and adds a reflected known modulus5 injectivity
fixture solely for branch-deletion detection. No search, model, target input,
source seed or resource limit changed. The protocol records this correction
before the next invocation. Do not treat the first invocation as exit0.

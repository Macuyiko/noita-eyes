# N159: coordinated support/order/phase recovery fails the fresh gate

**Neither first-pair fit recovered its planted key. No actual Eyes fit was run.**
The remaining six generated cases remain unrun under the frozen stopping rule.
This is a finite solver capability failure, not exclusion of the progressive
cipher model, proof of global optimality, or evidence about a language.

The model is the unchanged arbitrary shared83-symbol ordering, panel offsets,
fixed+1 clock and arbitrary shared support of size<=37. This adds the N154 joint
one-support-exchange/whole-ordering move after every eight joint phase/order
blocks and their support updates. It is a different neighborhood from N153;
it does not alter N153's failed gate or claim that more iterations there worked.

| First source / equivalent relabelling | Original | Conjugate |
|---|---:|---:|
| Prefix support violations /688 | 87 | 87 |
| Selected / true support size | 37 /26 | 37 /26 |
| Correct prefix codes /688 | 12 | 12 |
| Correct frozen suffix codes /348 | 8 | 8 |
| Correct q coordinates /83, including gauge | 4 | 4 |
| Correct panel offsets /9, including gauge | 1 | 1 |
| Exact key gate | FAIL | FAIL |
| Fit seconds | 163.7198653 | 164.7379910 |

Each fit completed all37 support sizes, two starts, four cycles and523032 native
assignments:196544 phase candidates and326488 support-exchange candidates.
Each fit has2368 phase blocks,2368 topK updates and296 exchange blocks. No600s
cap fired. Both prefix and suffix code accuracy are poor despite a broad selected
support. The supplied true key has prefix cost0 and predicts all suffix codes;
the method missed a known better compatible solution. This is not uniqueness.

The two cases have different raw inputs and hashes. They are equivalent under a
global symbol renaming, not independent statistical negatives or replications.
Their partial progress/error profiles are often identical but not everywhere.
A post-fit direct transport check finds equal selected offsets/support and gauge
shift0, but the selected q arrays are not exact transports. Equal final counts
therefore are not claimed to prove identical selected keys. Differences from
N153's scores are on different fresh generated sources, not a causal benchmark
of improvement or deterioration. The worker executions overlapped briefly;
reported times are execution measurements, not controlled speed comparisons.

## Independent audit

The stdlib-only checker imports no fitter or numerical optimizer. It reconstructs
all eight source keys, RNG draws and global relabellings using physical rotating
wheels, and checks8288 full source cells. All eight source prefixes cover all83
raw labels; generation was not conditioned on this outcome. Sixteen tiny cases
exercise4224 exhaustive assignment oracles covering every proposed phase/support
candidate. No tiny-result recovery rate is substituted for full83-key recovery.

All148 restart traces, initial RNG states, intermediate chosen keys/costs,
support histograms, monotonicity, profile winners and final selections are
independently checked. All5328 chosen phase/exchange q assignments have scalar
dual certificates, totaling35825472 inequality checks. These certify whole-q
optimality at those fixed offsets/supports. Unchosen large-instance candidate
optima and every one of1046064 native assignment calls are not independently
certified; no full-neighborhood/global optimum is claimed. Three mutated actual
key/cost/input artifacts are rejected.

The protocol, source and code hashes are in sources.json; each worker receipt
binds its exact prefix input, engine and worker hashes. Audit and dual artifacts
bind checker and selected-key hashes. Sources SHA256:
`51107d406d961d80e87591392a980ae0ee6cdbf77b8df0dca62e3b54b0863539`.
Engine SHA256:
`590203744dfde0a4355e8212d2dbe2a974501321c8c54b0f5fdc32f6ea661363`.
No fitting or source changes after generation/evaluation. The whole original
1036-symbol data/corpus.json remains the sole actual analysis corpus, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions zero-based/header-inclusive/half-open. Prefix688 and suffix348 are
synthetic evaluation coordinates here. Actual data was previously exposed and
no untouched target holdout or actual plaintext prediction is claimed.

Commands used `uv run --no-project --with numpy --with scipy python -X utf8 -B`
for prepare.py and each worker.py, and stdlib-only `uv run --no-project python
-X utf8 -B experiments/progressive_support_recovery/check.py`. Preparation,
both workers and checker completed with terminal exit0; no live jobs or timeouts.
The next useful step requires identifying evidence or a substantially different
inference method, rather than another unchanged descent/restart budget.

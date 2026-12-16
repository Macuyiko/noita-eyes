# N682: exact inner matching does not recover the shared pair chart

Blind source682000 returns UNKNOWN, best error16, after600.426 seconds,
1,743,950,000 chart proposals in16 native threads. No zero-error readout
witness was found. The actual fit remains unrun under the frozen source gate.
This does not exclude the pair model or establish any plaintext/key.

This is a different inference principle from N612--N615: eliminate all four
card permutations exactly using maximum-weight bipartite matching, and search
only the shared bijective chart by annealing. Its nonnegative integer error
is half the squared incidence mismatch after independently optimizing each
map's card permutation. Zero is equivalent to every supplied pair image
being correct in one shared chart. All auxiliary sets are invariant unions
of observed components, so their partial bijections extend to permutations.
A nonzero heuristic score is not a lower bound over all charts.

The best error fell from37 to16 by113.569 seconds and stayed there through
the ten-minute cap. No parameter, proposal, temperature or restart changes
were made during evaluation. Matching-guided proposals and random chart
transpositions used the same frozen25000-proposal batches and four
temperature schedules in all16 workers. No CP-SAT/presolve is involved.

The relative-map source has a71-label main component (actual68),22 possible
auxiliary sets (actual1573), and the same primary domain sizes26/29/27. Its
stutter is a known three-cycle on cards, sampled to give ten observed fixed
labels and a three-point moved chain plus one additional moved edge. This
is a calibration recipe, not an actual stutter-type assumption. There was
no topology repair, truth hint or source resampling. It is not a full cipher
plant. A known-chart diagnostic scores zero; that is not recovery.

Post-evaluation source diagnostic: the winning chart has the same five
auxiliary labels as the plant, but its best global card renaming matches
only51 of156 planted card incidences. This alignment was never supplied to
the fitter or used to select parameters/gate success. Thus error16 should
not be described as almost recovering the planted chart. Plant identity
is not required for gate success: any actual zero would have sufficed.

Independent standard-library audit: PASS in3.818 seconds. It checks all5760
tiny charts against explicit24-permutation inner oracles,256 incremental
swap/rollback states against independent full scoring, exact source RNG/maps,
all auxiliary sets, every worker's final chart and score using subset-DP
assignment instead of Hungarian paths, final optimal card permutations,
gate/configuration and hashes. Four tiny positives and four single-edge-
transposition negatives have the expected exhaustive optimum decisions.
This audits returned scores and candidates, not global optimality of the
heuristic search or an exhaustive full-size exclusion.

The sole corpus remains data/corpus.json, all1036 previously inspected
symbols. Raw coordinates are zero-based/header-inclusive/half-open, with
explicit offsets1..L-1 in four frozen windows. Their repeated-input/read-head
interpretation and the78+5 pair readout are hypotheses. No language, crib,
held-out prediction, full history or historical mechanism is established.
There is no recovered key. Code, corpus, source truth/chart, parameters and
results have exact hashes in source.json, source_fit.json and result.json.

Do not retry unchanged annealing schedules, seeds or runtime. A subsequent
test needs a different identifying structure or inference step. In particular,
the structure of the pointwise fixed-pair stabilizer may permit a direct
stutter constraint; that deduction was not retrofitted into this run.

Commands:

```text
uv run --no-project --with numba==0.68.1 --with numpy==2.5.4 python -B experiments/pair_matching_search/run.py preflight
uv run --no-project python -B experiments/pair_matching_search/audit.py --preflight
uv run --no-project --with numba==0.68.1 --with numpy==2.5.4 python -B experiments/pair_matching_search/run.py search
uv run --no-project python -B experiments/pair_matching_search/audit.py
```

Result receipt SHA-256:
`a80595d11547292be5d5e34138013c95e754c2a234f8e5baeb40b1c7b71d32cd`.
Auditor SHA-256:
`f4765841d9b4fc3e76b54d048430685b8944ed0894a9b6a0c221a4e9282511f7`.

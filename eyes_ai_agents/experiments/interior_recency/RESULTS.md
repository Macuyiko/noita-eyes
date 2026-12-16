# N79 — compact interior-insertion model is exact; recovery gate fails

**No Noita key or plaintext.** Five eligible full-size synthetic fits return
UNKNOWN with no incumbent after the frozen60-second native limit. Three
plants lack full prefix coverage and remain failed prerequisites. The ALL8
gate therefore fails: zero actual Noita, control or language fits occur.
This is a failed recovery method at its stated budget, not a cipher exclusion.

## New recovery formulation

N78 acquired an original community remove-and-reinsert-at-depth proposal.
Its reported synthetic constraint bottleneck motivated a different exact
formulation, not execution/import of its code. No developer construction
evidence authenticates this as the actual cipher.

One arbitrary common83-card initial deck; fixed insertion depth k; at most26
arbitrary active selector slots excluding k. Select, emit, remove, reinsert at
k. No extra update, supplied plaintext alignment, special header or panel key.
Mirror symmetry permits k<=41 while covering all83depths. All first symbols
are ordinary. N39's endpoint exclusion does not settle interior insertion;
the old C04masked two-bank fixture is neither loaded nor executed.

The new invariant is two side lists around the insertion position. A previously
emitted card enters the side selected by the next output. Within a side,
already introduced cards are ordered by most recent insertion, ahead of unseen
initial cards in their original relative order. Rank is therefore a count of
more recently inserted cards on the same side, plus unseen initially closer
cards for first appearances. The initial center has an explicit separate case.

`THEOREM.md` proves the exact formulas and converse replay. `model.py` uses
83global initial positions, insertion depth, binary direction classes,
globally shared initial comparisons and rank sums. It does not allocate a
fresh position for every card at every time. Plant0has30,957variables, of
which29,497are Boolean;688rank variables;689element constraints. Its model
proto text is16,203,486bytes. Compactness alone does not establish tractability.

## Frozen full-size outcomes

Each plant has all nine full canonical lengths (1,036 synthetic cells), a fresh
domain-separated key, arbitrary insertion depth and26slots. Endpoints0and82
are included before generation because full83-card coverage requires them for
these interior-depth plants; insertion depth is excluded. Endpoint insertion
is different, as clarified in `COVERAGE_SCOPE.md`; the fitted model does NOT
force both endpoint slots active. No generation/coverage retry occurs.
Plants0..3use IIDuniform letters;4..7use pinned Frankenstein letter passages.
Offsets are160000/172000/184000/196000. The source was previously exposed;
these are new keys, not new authors or Noita cribs.

Only688prefix cells enter workers.348suffix cells are reserved for evaluating
a returned frozen key. There is no suffix diagnostic when no key is returned.

| Plant | Source | Prefix coverage | Outcome | Worker-process seconds |
|---:|---|---:|---|---:|
|0|IID|83|UNKNOWN_NATIVE, no incumbent|64.018955|
|1|IID|82|UNKNOWN_COVERAGE, no worker|—|
|2|IID|82|UNKNOWN_COVERAGE, no worker|—|
|3|IID|83|UNKNOWN_NATIVE, no incumbent|64.025472|
|4|Frankenstein|83|UNKNOWN_NATIVE, no incumbent|63.962066|
|5|Frankenstein|80|UNKNOWN_COVERAGE, no worker|—|
|6|Frankenstein|83|UNKNOWN_NATIVE, no incumbent|63.864913|
|7|Frankenstein|83|UNKNOWN_NATIVE, no incumbent|63.869021|

All five native workers exit0and are reaped normally. CP-SAT9.15.6755 uses one
worker, fixed seed, default search, no hints/objective,60wall seconds and30
deterministic units. The parent180-second deadline includes startup/build and
would kill/reap; it is not reached. Actual native wall times are60.0257–60.0921
seconds, deterministic work20.5393–25.3485. These are soft native stopping
limits, not hard realtime ceilings. Total process time319.740427seconds.
Each search reaches113,519–250,748branches and5,069–24,136conflicts. No native
UNSAT flag, proof, compatible witness, key-accuracy value or suffix score exists.

The gate required exact initial order/depth modulo reflection, exact prefix
slot trace, zero prefix replay errors and>=90percent membership in the frozen
returned active set on suffix. It cannot pass without a returned key. Its
coverage failures cannot be repaired by replacing plants. The eight planned
paired synthetic controls are NOT fitted because positive admission fails;
their budget is not presented as an executed control result.

## Calibration and separate audit

-10,368exhaustive degree4key/depth/no-double length4stream cases, including
  2,592forbidden initial-center cases. All legal physical positions and
  directions match the compact formula; no alternative side assignment passes.
-64degree7keys,192length30panels/5,760cells, including endpoints and initial
  center returns, match literal deck motion.
-32tiny native whole-key systems:16SATand16UNSATagree with full initial-order,
  depth and selector-support enumeration. Every returned key physically replays.
-Zero native time/work limits retain UNKNOWN; a short satisfiable case returns
  a key under7-second limits. There are34tiny native calls, no full-size refits.

The independent checker imports no producer or compact engine. It uses explicit
two-bank lists, an independent timestamp/initial-priority rank construction,
and complete tiny existence enumeration. It verifies all8fresh keys, seeded
source/raw/slot regeneration,8,288full physical cells, all worker payloads,
prefix-only isolation, native parameters/stages/results, reaping, runtime-file
content hashes, result/code/input bindings and failed admission. It does not
replay discarded native branches, prove global infeasibility or independently
authenticate historical process execution. It is separate same-agent code,
not independent human review.

The original checker includes one actual broken-slot rejection and an
assertion-only corpus-deletion check. Its latter check is not a real-validator
negative. Separate `guard_inputs.py` tests actual rejecting validators on a
missing canonical cell and a suffix-contaminated worker payload, preserving
the original audit. No gate, fit or scientific result changes.

An environment-introspection quoting error occurs before any fit, and one
read-only summary hits uv cache-lock AccessDenied during the live batch. The
summary succeeds on the required escalated retry without restarting workers.
`FAILURES.md` preserves both and the audit-scope correction. No numerical
preflight, fit or semantic audit fails and is then relabeled successful.

## Bindings, scope and follow-up

Canonical corpus SHA256 remains
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
All1,036actual cells are integrity-loaded, never substituted with plants and
never fitted. Positions are zero-based/header-inclusive/half-open. Synthetic
slot, direction and rank indices are different named coordinate systems.
Pinned Frankenstein source SHA256 is
`2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42`.
The index binds exact code, preflight, full plant/key and native artifact hashes.
It hashes normalized source as canonical-JSON text, not raw ASCII text bytes.

- Preflight SHA256: `9cca3495330464926301490d66f2dcdf5ae440434726d8f920501df2be0516b3`.
- Index SHA256: `0136c1cf7a352c2fb863084dc61f91901426b614a475468ef906820739f86877`.
- Separate audit records its own source and exact index hash.

An arbitrary initial order costs log2(83!)about413.9bits before insertion depth,
selector-set, letter map, model, input/selection and resource costs. None is a
recovered historical key. No plaintext or shorter-description solution claim.

```text
uv run --no-project python -X utf8 -B experiments/interior_recency/mechanics.py
uv run --no-project --with ortools==9.15.6755 python -X utf8 -B experiments/interior_recency/native_preflight.py
uv run --no-project --with ortools==9.15.6755 python -X utf8 -B experiments/interior_recency/run.py
uv run --no-project --with ortools==9.15.6755 python -X utf8 -B experiments/interior_recency/check.py
uv run --no-project python -X utf8 -B experiments/interior_recency/guard_inputs.py
```

Writers refuse original-result overwrites. Summarizer/mechanics are read-only;
use a fresh copy for a complete rerun. No foreign code execution, new HTTP,
old executable dependency, actual cipher fit, commit or push in N79.

After these outcomes, the user explicitly authorizes more solving time where
warranted. N80separately freezes one10-minute runtime probe on the first
eligible existing plant with unchanged model/input/seed. That later diagnostic
does not extend any original N79fit or erase this failed ALL8gate and its
three coverage failures. The puzzle, actual mechanism/key, meaningful full
plaintext and distinguishing validation remain unresolved.

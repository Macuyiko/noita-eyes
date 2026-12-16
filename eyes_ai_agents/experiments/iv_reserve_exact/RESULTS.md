# N184: joint placement source gate failed for stride2

The full 82-token q/support search recovers the planted stride1 prefix key
and its global relabeling, but both stride2 views exhaust the fixed one-million
rank-test budget. The four-case source gate fails. ALL664 planned actual/control
branch jobs are UNRUN. No new Noita model exclusion, key, language, plaintext
or solution follows. N183's scoped stride0/41 exclusions remain unchanged.

The model is N183 first-cell IV swap, non-top body emission/swap followed by
reserve rotation, common83-card reset, globally at most30 selectors. A unit
stride has representative1; the even nonzero class has representative2.
Unknown q assigns ALL82 non-u tokens bijectively to initial reserve positions.
The support union contains q(token)+a*t mod82 at every fitted body cell. This
is full prefix feasibility, not an eight-token subset witness. No letters,
language model, crib, source-text alignment or supplied q enters the search.

All1036 corpus cells load from data/corpus.json. Search uses only679 body cells
full[1:floor(2*n/3)), t=fullpos-1; zero-based/header-inclusive/half-open. Original
cut is not recomputed after removing the first cell. The348 suffix is not
searched, and all actual data were previously exposed. Full stream hashes
check lineage without selecting a suffix fit.

| Source view | Stride | Result | Rank tests | States | Retained closed nodes |
|---|---:|---|---:|---:|---:|
| seed184001 | 1 | SAT | 26077 | 82 | 0 |
| global184101 | 1 | SAT | 26077 | 82 | 0 |
| seed184002 | 2 | UNKNOWN_TEST_CAP | 1000000 | 3734 | 3704 |
| global184102 | 2 | UNKNOWN_TEST_CAP | 1000000 | 3751 | 3720 |

Each original source has a fresh random deck and30 selectors, iid uniform
selector choices and random IVs at the nine corpus lengths. They are mechanical
fixtures, not source texts. Related global relabelings are not independent
replications. All four fits used identical caps: one million attempted ranks,
15000 states, five wall seconds at state entry; neither state nor wall cap hit.
No retry, longer budget, alternative anchor or postfit source replacement.

Stride1's selected normalized q and exact support equal the supplied truth;
its frozen key admits348/348 suffix selectors in both views. This is conditional
decision/key recovery at a supplied true head on ONE source, not recovery of
an unknown head, proof of uniqueness or a Noita language/key. Its search key
SHA256 is5b852569dd3db5aff89fef404563e9bae8c3e5ddd249a76a4dcdeb01273c12ae;
related-view key985c268c588c46a7cf71718d1b6580c873124e24fa419833b93dd38bf8ea7107.
Stride2's true q passes supplied-key checking separately, so an available
solution is known to exist; the search has not found it. UNKNOWN is not UNSAT.

## Independent checks

The checker imports only audit_core.py, which uses literal sets and imports
no search, producer or N174 codec. It reconstructs token ownership, checks all
input/code/source-key hashes, source RNG and2054 physical source body cells.
Every7424 retained closed source subproof node is checked, even though both
larger searches are UNKNOWN. Each node must cover all legal ranks with exact
child states. No partial root is accepted as a full exclusion.

Preflight compares50 tiny pattern cases against13950 exhaustive q assignments,
including a nontrivial injectivity branch, and verifies all4 closed tiny nodes.
Zero/one-test interruption behavior passes. Four damaged inputs/certificates
are rejected, including a damaged retained UNKNOWN subproof. These are checks
of reported decisions/certificates, not replay of every search counter/timing.

The initial preflight command exited1: the modulus3 negative fixture closed
with an empty root domain and had no branch to delete. That producer is kept
as run_before_fixture_fix.py, with failure scope in PREFLIGHT_FAILURE.md. Before
any source input or target fit, the protocol was amended to retain that case
and add the reflected modulus5 N166 injectivity fixture. Independent exact
text comparison verifies this was the ONLY producer change apart from the
case-count log. Corrected producer and final checker both exit0. No model,
search algorithm, budget, source seed or target fit changed after evaluation.

The intended matched controls are the first two N182 joint controls and N183's
global relabeling. Their saved rows and N183 audit lineage are checked. Their
new q searches remain UNRUN, along with actual. Do not report control outcomes,
p-values, full-model compatibility or exclusions from this experiment.

Commands:

```
uv run --no-project python -X utf8 -B experiments/iv_reserve_exact/run.py
uv run --no-project python -X utf8 -B experiments/iv_reserve_exact/check.py
```

Exact inputs, resource/selection rules and code hashes: inputs.json. Per-view
patterns, source keys, frozen outputs and partial proof DAGs: inputs.json and
four json.gz files. Report/audit bind their bytes and record the failed gate.
The next useful change must address the even-stride inference structure rather
than retry this unchanged search with a larger budget.

# Two valid overlapping isomorphs cannot both mean repeated ordinary-deck words

The registered traces

- H2: E4[57:90]~E5[58:91],33cells;
- H4: E4[68:98]~E5[69:99],30cells

are each genuine raw isomorphs. Nevertheless, under the ordinary fixed-position-
permutation/emit-top model, they cannot BOTH describe an entry card followed
by an identical plaintext operation word. This tests a hypothesis about the
matches, not whether the raw matches exist.

## Direct certificate

The trimmed H2 hypothesis equates operation positions E4[58:90] with E5[59:91].
The trimmed H4 hypothesis equates E4[69:98] with E5[70:99]. Their overlaps join
into one40-operation identity E4[58:98]~E5[59:99]. Including entry cards, this
requires one label bijection on E4[57:98]~E5[58:99]. But:

| E4 raw position/value | Corresponding E5 position/value |
|---|---|
| [67] =26 | [68] =54 |
| [90] =26 | [91] =73 |

One bijection cannot send26to both54and73. The first joined trace failure is
already at33operations, entry-inclusive windows E4[57:91]~E5[58:92]. No key,
initial deck, language, selector cap, reset policy or finite group choice can
repair this particular conjunction under the stated ordinary semantics.
At least one of these two operation-word interpretations must be false.

## Exhaustive small hypothesis audit

The12stored examples reduce to four maximal traces plus nested shifts: H1,
H2,H4,H3, as listed in PLAN.md. All16subsets were tested by closing forced
operation equalities and checking every pair of forced-equal word starts.
The only minimal inconsistent subset is{H2,H4}. Its supersets also fail.
The three primary trimmed hypotheses{H1,H2,H3} have no contradiction in this
necessary test; their status is UNKNOWN, not a constructed compatible key.

This is not N236's original off-by-one failure: first matched cells are now
correctly treated as entry states. Nor is this N237's reserve-clock restriction:
the contradiction here uses only ordinary fixed position permutations and the
joint operation-word hypotheses. Different/state-dependent/homophonic choices
for identical plaintext characters, noninjective readouts and other timing
remain outside scope. It does not force a nonordinary cipher; one observed
isomorph may simply not represent a repeated plaintext word.

## Validation

Before actual evaluation, four fresh83-card physical supplied-key fixtures
generate two different deck states followed by the same40operations. Their
overlapping33/30cell hypotheses pass all subsets. A synthetic negative has
both individual local isomorphs valid but their joint extension invalid; only
the conjunction fails. Exact keys, initial decks and seed254001 retained.
Global affine raw-label renaming repeats all16cases unchanged; mechanical
invariance, not a statistical null or independent replication.

Independent checker uses graph components instead of union-find, previous-
occurrence signatures instead of partial label maps, explicit card-position
physical replay, all subsets/forced words/minimality/registered-window coverage
and direct certificate. Fresh auditPASS, bound to current source/input/code
and protocol hashes. No model, window or hypothesis changed after outcome.

All1036 sole corpus cells loaded. All raw coordinates zero-based/header-
inclusive/half-open. A trace[s:s+L]hypothesis concerns operation positions
[s+1:s+L], with entry[s]. All target data previously exposed; exact
retrospective logical exclusion, no blind forecast or statistical p-value.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/overlap_word_closure/run.py
uv.exe run --no-project python -X utf8 -B experiments/overlap_word_closure/check.py
```
Exact input/relation/key/code/plan/result hashes in result.json and audit.json.
No recovered mechanism, key, language or plaintext; puzzle remains unsolved.

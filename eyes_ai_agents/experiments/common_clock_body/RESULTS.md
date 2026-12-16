# N167: exact common-clock exclusion with one initial cell outside the cipher

**The common-clock<=37-input-code model is impossible even when each panel's
first symbol is omitted and its body resets to the same clock.** The actual
body-prefix contradiction has195876nodes and a fully checked root certificate.
This complements N166's ordinary-first proof; neither result is a decryption
or a claim about the first symbol's true function.

The precise hypothesis is a shared arbitrary83-symbol ordering and arbitrary
input supportS<=37, a common constant nonzero clock step and common starting
phase for every body. Step/base normalization is the N165 coordinate argument.
Step0 is separately impossible because the retained body prefix uses83raw
labels, while a static ordering on<=37input codes emits at most37labels.
Independent panel phases, header-driven different starts, variable clocks,
larger input code sets and other encodings/mechanisms remain outside scope.
No alphabet/language/plaintext or header interpretation is established.

## Explicit coordinate conversion

All1036 actual symbols are loaded from data/corpus.json, unchanged. For this
alternative model full[0:1) is deliberately excluded perpanel:9cells total.
The whole modeled body has1027cells. Search uses only
full[1:floor(2*n/3)), totaling679cells, in named body coordinates
b=fullposition-1. This is NOT floor(2*(n-1)/3). The original348suffix cells
full[floor(2*n/3):n) stay outside search. The checker reconstructs time residues
directly from full positions, independently of slicing/enumeration.

For a raw labelc and candidate rankr, the input contribution is
{r-b mod83:c occurs at bodytimeb in the retained prefix}. All label ranks must
be distinct, and all contributions must fit inside37positions. The unchanged
N166 search produces a complete branch/memo DAG; the independent checker uses
literal sets, verifies every allowed rank/transition/empty leaf and complete
root coverage. No heuristic minimum or native UNSAT flag is substituted for proof.

Deleting a first cell weakens the constraints. Body UNSAT therefore also
contradicts an ordinary-first common clock: bodytimes shift by1, absorbed by
translating the arbitrary support. N166's prior execution/proof is preserved;
this is new evidence for the explicitly different body model, not a retroactive
scope change. Omitting additional cells or allowing first symbols to select
different panel phases was not tested.

## Results, budgets and controls

| Dataset | Independently checked result | Completed proof nodes |
|---|---|---:|
| Fresh external-headerK26 source | SAT prefix witness, not sourcekey;344/348suffix membership | 1142 |
| Fresh external-headerK37 source | SAT, happens to match sourcekey;348/348suffix membership | 6049 |
| Actual body prefix | UNSAT, complete root | 195876 |
| Matched control0 body | UNKNOWN at60million union tests | 515384partial |
| Matched control1 body | UNSAT, complete root | 126625 |
| Global raw rename0 body | UNSAT, complete root | 192481 |
| Global raw rename1 body | UNSAT, complete root | 192144 |

Every case received the prospectively fixed60million tests/750000states/90s
safety limits. This larger budget was frozen for the harder body scope before
generation/search; none of N166's ordinary-first cases was rerun. Actual native
search completed in3.2760881s,22651944reported tests/195876states, below all
limits. Matched0reached the test cap normally in14.7612299s; its unfinished root
remainsUNKNOWN despite individually valid closed subtrees. No retry, extra limit
or post-result model change was applied. The other native cases took0.0214..5.7731s.

The controls are the same two hash-bound N44/N165 full structured controls and
two newly fixed global renamings, all transformed by the same first-cell omission.
Full perpanel equalitypatterns, known copy contexts and histograms are preserved
as documented before omission; no new body per-label histogram equality is
asserted. A global raw renaming is exact invariance, not an independent negative.
There is no pvalue, target/control rank or independent-replication claim. Complete
certificate validity alone supports the scoped exclusion.

## Independent checks and artifacts

The checker imports neither producer nor native search. It verifies1229701
completed proof nodes across cases, including partial closed subtrees on the
UNKNOWN control, and rejects three damaged actual timing/pattern/root-coverage
artifacts. All33 preregistered n5cases agree with3960 exhaustive q assignments;
the adversarial injectivity case now prospectively requires a nontrivial
branch/empty-domain proof. This incorporates N166's late coverage supplement
without pretending it was part of that older preflight.

Both fresh source RNG keys and independent external headers are regenerated;
2054body cells replay through physical wheels. Source headers are outside the
cipher and unconstrained at the header/body boundary; no conditioning or retry
was used. SAT witnesses establish compatibility only: theK26 witness is not
the planted key, and theK37 match is not a uniqueness/general recovery result.

- Actual target.json.gz SHA256:
  `fc882b8eaec2de61055da6692f014bc95956a9941ee4c01c605ffd9a23eefa4a`.
- Input bundle SHA256:
  `cc84b16d88990ed2bd0179741a8057c3230f7e084c3afcea0cdc0f2a08ca634c`.
- Producer report SHA256:
  `8821b5efa965efcdfeea4e0bfb6b24ebeb902f1ca840681fe7bd87b4792c2a4e`.
- Independent checker SHA256:
  `310f28664a3f273b91b324437e54672da0075207ebc04619d89aa2ef94cb63f7`.

Per-case artifacts bind exact input/helper/producer hashes. audit.json binds
all certificates, source/control hashes, coordinates and outcomes. The native
helper is byte-unchanged from N166. No protocol/model/input/search change after
execution. Stdlib-only commands used `uv run --no-project python -X utf8 -B`
with prepare.py/run.py/check.py in this experiment. Native session15421 and
checker49305 completed exit0; no live jobs/process timeouts.

Sole actual corpus remains full1036 data/corpus.json SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Default coordinates zero-based/header-inclusive/half-open; converted bodytime
explicitly named. All actual data previously exposed; no untouched prediction,
historical key, language, plaintext meaning or puzzle solution recovered.

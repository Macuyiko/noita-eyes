# N166: exact exclusion of the ordinary-first common-clock <=37-code model

**No arbitrary shared83-symbol ordering and input set of at most37codes can
generate the688-symbol prefix under the common linear-clock model, with all
first symbols ordinary.** The complete actual contradiction certificate has
144410nodes and is independently checked. Thus this model needs at least38
input code values. This is a scoped mechanism exclusion, not a solution, a
language conclusion, or a rejection of arbitrary clock/deck ciphers.

The statement uses the documented canonical trigram representation. Different
panel phases, variable clocks, input sets>=38, omitted/special first symbols,
other encodings and other mechanisms remain outside this result. N165's
earlier finite search remains recorded as inconclusive; this new exact proof
closes its precise common-clock<=37scope without rewriting that experiment.

## Why the certificate is sufficient

For each raw labelc collect prefix timesT_c, modulo83, across ALLpanels. If its
unknown rank isr=q(c), its decoded input codes include every member of
P_c(r)={r-t mod83:t in T_c}. All83ranks must be distinct, and the union of their
contributions must fit inside37positions. There is no plaintext alignment or
letter assumption in these necessary-and-sufficient prefix conditions.

The search fixes the largest pattern's rank0 by common q/S translation (a
gauge, not a known key), then branches over ranks while accumulating that union.
Unlike N136's independent perpanel pattern projection, it preserves each raw
label's SAMEtranslation across panels and global injectivity of q.

The checker imports neither search nor producer. It rebuilds contributions as
literal position sets, checks every allowed rank and branch, every empty-domain
leaf, every state transition and acyclic memo reference, and coverage of the
complete root. Extra pruning or an unproved native UNSAT flag cannot establish
the result. Global ordering assignments are not individually enumerated; exact
branch coverage and certified empty domains cover them all.

The complete proof mentions9raw variables, including its anchor:
13,19,26,30,34,47,60,75,80. At most7are simultaneously assigned along its
recorded paths. This is a post-fit inventory, not a minimal-core claim. Labels34
and80 occur as first cells, so this does NOT remove the ordinary-first
restriction or validate a body-only reading.

Nonzero common step a and common base b add no separate family when q and S
are arbitrary: N165's coordinate transform
qprime(c)=a^-1(q(c)-q(0)), Sprime=a^-1(S+b-q(0)) gives step1/base0 and preserves
cardinality. This does not apply to constrained numeric/contiguous supports.
Step0 with<=37codes cannot emit83distinct raw labels. No panel-specific phases
are absorbed by this common-base equivalence.

## Positives, controls and finite budgets

| Dataset | Native and independently checked outcome | Completed proof nodes |
|---|---|---:|
| FreshK26 common-clock plant | SAT prefix witness; not truekey;343/348suffix membership | 11 |
| FreshK37 common-clock plant | SAT; happens to equal givenkey;348/348suffix membership | 28228 |
| Actual prefix | UNSAT, complete root certificate | 144410 |
| N44matched control0 | UNKNOWN at20million rank/union tests | 181571partial |
| N44matched control1 | UNSAT, complete root certificate | 126625 |
| Global raw rename0 | UNSAT, complete root certificate | 140817 |
| Global raw rename1 | UNSAT, complete root certificate | 147771 |

The K26 witness demonstrates why compatibility is not key recovery; it misses
the source key and does not cover all suffix codes. The K37 witness is not a
uniqueness or general blind-recovery result. Both full1036source keys/RNG draws
are independently regenerated and2072physical-wheel cells checked. The search
receives raw prefixes only, not the supplied source keys.

All seven cases have identical limits:20million union tests,250000entered
states,60s safety between states. Actual search completed in2.1942601s with
15631146reported tests and144410states, below every limit. The controls/source
runtimes range0.0033..4.8223s. Native counters/times are recorded performance
receipts, not independently replayed counts of every algorithmic operation.
The matched0root is unfinished and staysUNKNOWN: its valid closed subproofs
are not a proof of global infeasibility. No retry, increased budget or changed
scope rescued it. No pvalue, target/control rank or independent replication is
claimed. Global renamings are exact invariances; matched controls preserve
known contexts/histograms/no-doubles per their N165/N44 source binding.

## Audit coverage and late adversarial fixture

The independent checker validates769433completed proof nodes across all cases,
including completed subtrees on the UNKNOWN case. Thirty-two preregistered
n5 cases agree with3840exhaustive q assignments; these particular cases have
no nontrivial closed branch nodes. That coverage limitation was noticed after
evaluation and is explicitly retained.

A separate late supplement adds an adversarial n5/cap2 example with a
two-node branch/empty-domain proof. Its relaxed noninjective rank assignment
fits2positions but no permutation does (all120q checked). Deleting its allowed
root branch is rejected. This tests the important injectivity/branch-coverage
path without altering the original32fixtures, search/model/limits or actual
result. It is post-evaluation audit strengthening, not a new prospective gate.
The original checker also rejects three damaged actual timing/pattern/root
branch artifacts. Actual exclusion depends on the fully checked root proof,
not successful heuristic key recovery or the supplementary fixture alone.

The full1036 corpus is loaded unchanged. Native constraints use only the
declared688prefix;348suffix cells never enter search. All actual data was
previously exposed, so no untouched prediction or language/meaning is claimed.
Position conventions remain zero-based/header-inclusive/half-open.

## Artifacts and execution

- Actual certificate: target.json.gz, SHA256
  `8dd5e76c29b08bc72e201a92f6b4ddb1c2e321507340fb4eb606ea950549c616`.
- Input bundle SHA256:
  `1061b096856ab029c22226be01e8b01d5758243d527694aa8630cac679b6e8ea`.
- Producer report SHA256:
  `d48b44213d5890ee33be22ddbcd6b85e118587da5c898e861156b2eb828c81cd`.
- Independent checker SHA256:
  `1051d80f317ed9e7351ed437dcc32ade1793aac28fbb9ebfec2f4bacfa875804`.

Every case artifact binds input/search/producer hashes; audit.json binds all
case hashes and exact native outcomes; supplement.json binds its code, fixture
and original proof. No native protocol/model/code/source change after execution.
Commands used stdlib-only `uv run --no-project python -X utf8 -B` with prepare.py,
run.py, check.py and supplement.py in this experiment. Native session89489 and
checker80550 completed exit0; supplement exit0. One internal matched-control
case reached its declared test cap normally. No live jobs or process timeouts.

Sole actual data/corpus.json remains full1036 SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
No historical mechanism, key, plaintext, language or puzzle solution recovered.

# N361: finite-action function encoding builds; full-size recovery remains UNKNOWN

All four native jobs timed out without a key: two fresh known-answer cases and
the two unchanged frozen source assignments. No source assignment is excluded
or identified. No plaintext, complete action, initial deck or historical key
was recovered. The useful implementation result is that the finite83-position
problem now reaches solving without N321's500000inequality preparation cap;
that is not demonstrated recovery capability.

| Job | Input characters | Trie nodes | Assertions | Formula bytes | Native seconds | Result |
|---|---:|---:|---:|---:|---:|---|
| fresh source0 | 9 | 56195 | 7004 | 923736 | 30.077 | UNKNOWN timeout |
| fresh source1 | 9 | 56227 | 7004 | 923736 | 30.073 | UNKNOWN timeout |
| frozen control letters | 23 | 56309 | 11652 | 1189263 | 30.121 | UNKNOWN timeout |
| frozen actual printable | 30 | 56063 | 13976 | 1307476 | 30.131 | UNKNOWN timeout |

Build times were0.566–0.750seconds, serialized formulas all below1.31MB. Every
job completed normally with exit0 and was reaped; the parent guard did not
trigger. Native request was30seconds, parent wall limit120seconds and sampled
private-commit limit1536MiB. Sampled peaks were366743552–408330240bytes. These
are soft native timeout observations, not exact hard30second deadlines or a
controlled performance comparison with N321. No retry, budget extension,
alternate witness selection, head retuning or source reselection followed.

The model uses ordinary shared fixed position permutations, permute then emit
top, with arbitrary independent initial decks. Raw0 is external; all1027body
cells are constrained. The old N318/N320/N321actual-printable and control-letters
passages are retained verbatim. Their profiles differ; they are not a matched
statistical comparison. Source membership, language and plaintext are hypotheses.

Unlike N321, this experiment explicitly adds distinct P_char(0)heads, the
ordinary-deck reversibility condition. It therefore tests a stronger conjunction;
it does not rewrite N321's unaugmented degree problem or turn an old timeout
into an exclusion. The two fresh full-nine-shape keys have9distinct nonzero
heads and random remaining permutation entries, with random independent decks
and input strings; no coverage conditioning or replacement was used.

Each shuffle and each independent panel frame is a forward/inverse function
on exactly the83valid7bitvalues. Range constraints and both inverse identities
at all83points enforce finite permutations. The45other7bitvalues are not states.
For a panel, absorb its first source operation into Q=D0 o P_p0. The remaining
source prefix p1..pt is applied in REVERSE traversal order from position0,
giving P_p1(...P_pt(0)). Qmaps that position to the observed body outputt.
The first input is absorbed in the independent frame, not silently deleted.

This directly couples all shared generators and panel frames without expanding
pairwise distinguishability relations. Symbolic trie node count is NOTa card-
count bound; tens of thousands of nodes may project onto83physical positions.
The source's first plaintext character, unseen permutation entries and panel
frames remain unknowns in the fit. Independent raw labels are not equated
across panel frames.

Before full jobs,26tiny cases were checked against complete enumeration of
head-distinct two-letter permutation keys and initial decks:4SAT/22UNSAT,
all decisions agreed and all returned tiny keys physically replayed. The
parent time and sampled-memory guards were exercised and reaped correctly
using the pinned corrected N343runtime. Full jobs used Z3-4.15.3 with one
query each. Both fresh unknown-key diagnostics failed to return a model.
The two frozen source jobs were explicitly prespecified as exploratory even
if calibration failed, useful only if a SATwitness could be independently
replayed. None returned one. No full-size native UNSAT was reported; the plan
would have treated an uncertified native negative as insufficient for exclusion.

The independent checker imports no encoding/solver module. It uses inverse
positions to replay all2054known-source body outputs, checks concrete absorbed-
frame endpoint equations, regenerates tiny brute-force decisions and witnesses,
checks unchanged target/control passage bindings, all four formula hashes and
assertion counts, trie sizes via distinct-substring counts, package-version
records, input hashes and process receipts. PASS. This validates setup and
recorded outcomes, not solver deductions, a key recovery or a full-size proof.

The sole corpus remains all1036cells. The nine explicit external raw0cells are
not cipher inputs in this hypothesis; the1027bodycells are all constrained.
No suffix was held out or predicted, no new text was selected, and all target
and source assignments were already exposed. Raw coordinates are zero-based,
header-inclusive, half-open; bodyt corresponds to rawt+1. Source character0
appears in the absorbed frame Qand reconstructed D0explicitly.

Inputs SHA256:
28d7188ce3f4a3d140cc934194e576e695b4e9b211753c5ef1d4bf916142757d.
Process receipt SHA256:
6e85c3a7b43b777f9f252a8a4230e15ca3004e04dd54b3518bb2b6d3a7e99cfb.
Checker SHA256:
32c53420082e0af09f2b8094d3718b90901d8db7bf4d66435efb9bb82179243a.
All formulas, source/control/job/code/runtime/plan and supplied-key hashes,
guard probes and terminal worker logs are retained. There is no selected
unknown key to hash because no full-size model was returned.

This representation is parked at its frozen budget. Further unchanged native
time or a different encoding alone is not justified by successful construction.
Independent identifying information or demonstrated full-size recovery is still
needed before these source assignments can advance toward a decryption.

Commands:

    uv run --no-project --with z3-solver==4.15.3.0 python -X utf8 -B experiments/finite_action_functions/prepare.py
    uv run --no-project --with z3-solver==4.15.3.0 python -X utf8 -B experiments/finite_action_functions/driver.py
    uv run --no-project python -X utf8 -B experiments/finite_action_functions/check.py
    uv run --no-project python -X utf8 -B verify.py

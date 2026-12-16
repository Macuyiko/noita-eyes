# Are long pattern matches distinctive after a full position search?

Retrospective question, not a cipher hypothesis: maximum deranged isomorph
length over EVERY pair of distinct suffix starts, including same-panel overlaps.
Deranged means every aligned raw pair differs. A single partial bijection must
hold across the entire window. This selects the type of the four previously
inspected zero-fixed-point examples; selection/exposure is acknowledged.
Secondary descriptive statistic: maximum isomorph with at least one nonliteral
pair. Overlapping windows do not become replications: report one max per corpus.

Target all1036 data/corpus.json values, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All positions zero-based/header-inclusive/half-open. No first cells omitted.
All data previously exposed; no held-out/blind claim or plaintext assumption.

Control construction: within each panel, preserve the full directed adjacent
pair multiset and start/end symbols by randomizing an Euler trail. Collapse
every occurrence of every globally repeated raw4gram into an indivisible path
atom (merge overlapping protected edge spans). Protect the first3 edges and
any overlapping protected span as a fixed prefix atom. Reorder remaining path
atoms only via shared endpoints. Thus every original literal copied run of
length>=4 remains intact. Require EXACT equality of the global repeated4gram
counter as an additional admission test, not merely preservation of some copies.
This preserves panel-specific symbol counts, all directed bigrams/no doubles,
headers/common opening, and original long literal-copy content. It does not
preserve every abstract repetition pattern; that is the signal being tested.

Budget16 controls,32 attempts each, seeds233000+j; first admissible distinct
control with >=64 changed positions, selected WITHOUT looking at either
statistic. Failed admissions reported UNKNOWN, no replacement seed or relaxed
threshold. Apply the identical exhaustive position search to target and admitted
controls. These randomized Euler trails are NOT a proven uniform sample from
a conditional distribution. Report empirical ranks/descriptive comparison,
not an exact p-value, significance claim or statistical exclusion.

Falsifier for priority: if comparable long matches occur regularly in controls,
their length alone is a weaker reason to privilege the recorded alignments.
A larger target maximum warrants closer examination but proves no plaintext.
Do not add another length threshold or score after evaluation.

Recovery: a synthetic40cell deranged substitution copy must be detected at
its supplied alignment; an injected repetition collision must break that match.
Independent checker uses explicit forward/reverse partial maps, distinct from
the producer's canonical-prefix comparison, to re-evaluate every maximum and
verify every control's counts, copied paths, prefix and source hashes. Record
input, plan, code, controls, and results; no language fitting or old frameworks.

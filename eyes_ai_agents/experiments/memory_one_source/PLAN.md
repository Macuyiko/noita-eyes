# Source gate for stationary previous-cipher feedback, without a wheel key

Model: c[t]=F(c[t-1],p[t]) with one shared stationary table F, injective in p
for each fixed predecessor. No hidden clock/longer state, plaintext feedback,
homophones or variable-length coding. No26-letter or other arbitrary input cap.
Includes keyed previous-output-omission encoders, but a relaxed F witness does
not establish that narrower ordered-alphabet model.

Use all1036 sole corpus symbols. Only E1/W1/E2 constrain this necessary subtest;
their full rows are used, not cropped forecast fixtures. At rawt>=1 the previous
cipher symbol is known. Raw0's input/initial state is unconstrained: it may be
metadata or ordinary first text. Hypothetical source passages cover raw[1:n]
of each P panel. Thus failure also rules out a longer same-source passage with
an ordinary first character, whose suffix would need to pass this relaxation.

Deduction: equal (previous,current) pairs force equal p; for equal previous,
different current forces different p. Because the P panels have equal c[1:25],
their p at raw[2:25] share23characters then branch3ways at raw25. Their raw1
input may differ since their raw0 predecessors differ. This is derived from
the memory-one model, not an arbitrary header-length fit or plaintext crib.

Source: unchanged pinned Gutenberg45046 Finnish Grimm collection, two existing
fi_letters/fi_space profiles from N146/N250. This remains a candidate source
motivated by the historical lumikki mix-in, NOT an established language/key.
All starts/overlaps within each fixed normalized text, full body lengths98/102/
117 required. No tale selection, new edition, repairs, cross-source/profile mix.

Budget: enumerate all source23prefix forks at source offset body_start+1,
retain all local full-panel-compatible passages; DFS all P triples or stop at
first jointly compatible one, with deterministic1000000join-node cap per
profile. Cap exhaustion is UNKNOWN, not exclusion. No nine-panel join, language
search, arbitrary alphabet key fitting or budget expansion follows this gate.
No P triple => exact source/profile/model conjunction exclusion; a triple =>
P-only compatibility, not full key/plaintext/source identification.

Before target/source matching: 768tiny loopless3-state/binary-input cases must
agree with exhaustive stationary encoder keys; full-shaped fresh37- and63-input
plants with known shared-table keys and true P source passages must retain
their true triple under the same search. Duplicate/lost-branch negatives check
source indexing. Global raw renaming must preserve all source constraint pairs
exactly; this is invariance, not a statistical null. All target/source previously
exposed; full consistency gate, no unseen split or predictive accuracy claim.

Independent checker uses per-predecessor input/output pattern partitions for
local domains and cross-panel pair-compatibility graphs for joint existence,
instead of producer pair-list filters and incremental table merging. Bind all
corpus/raw-source/normalized-source/code/plan/synthetic-source/table-key hashes.
Raw positions zero-based header-inclusive half-open; normalized source offsets
separately named. Stop on evidence earned, not further solver engineering.

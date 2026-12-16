# Authorable rank charts for the moving-triple mechanism

Model is N718's9-card stable-extraction moving blank,80allowed3-position
commands (exclude012/013/034/345). Exactly84unordered triples,83tiles+blank.
Instead of an arbitrary83!chart, use lex or colex ranking of9choose3, omit
one initial blank rank k0..83, and place tile c at nonblank rank(a*c+b)mod83,
a1..82,b0..82. Initial head first3cards are the blank set; all3!*6!=4320
orders possible and common across panels. Both chart orders are included
without claiming independence; card relabelling may give equivalent keys.
Total2*84*82*83=1,143,408charts, no free lookup table, no PT word ties/language.
All raw position0symbols ordinary under this model (actual semantics unknown).

Question/falsifier: can any chart/head encode training prefixes? Freeze first
complete compatible chart/head in this parameter order, then check suffixes.
Training cuts floor(4L/5) per panel; all1036solecorpus cells loaded, remainder
explicitly reserved. Target fully exposed historically: retrospective check,
not blind discovery. Actual/control suffix check is command legality, not a
plaintext/ciphertext forecast without known input. A failed frozen tail does
not exclude other prefix-compatible keys or justify reselection.

Exact necessary screen: initialize ordered head blocks[blank,complement]. A
selected triple's possible positions range over permutations inside current
blocks. Count all possible3-position sets and compatible forbidden sets; if
all possibilities are forbidden, reject. Refine blocks by stable extraction
of selected cards; ignore earlier within-block legality correlations, so this
is sound but not sufficient. After membership histories distinguish cards,
head order is exact. Every survivor gets complete4320-head replay until first
legal common head (or exhaustion). No arbitrary initial-head pruning.

Native finite census: all charts per case,16fixed key-index chunks, no fitting
heuristic/restarts,120s per chunk watchdog. Retain uint16reject-position receipt
per chart (65535survivor); UNKNOWN chunk prevents exclusion. No native SAT solver.
Independent auditor checks ALL rejected charts with a different representation:
per-card full membership-history integers, arbitrary-precision sort, exact
possible position sets. Replay every surviving complete key physically.
Tiny5-card ordered-block possibilities checked against explicit initial heads.

Sources: seeds789000/789001, one lex/one colex, fixed random a,b,k and head;
full9-panel shape, iid80commands, no rejection sampling/word ties. Source
coverage reported, not rerolled. Withhold keys and commands during census.
Fit first4/5CT prefixes; freeze first complete inferred key. Predict each source
suffix using the held-back true commands, from the inferred post-prefix state.
Both complete reservedCT predictions must pass before actual/control inference.
Recovery means future-equivalent physical key, not original raw parameter IDs.

Then actual and frozen N770Euler controls0/1, same census/selection budget.
Controls preserve histograms/bigrams/copied paths/H3 etc, no significance or
uniformity claim from2samples. No extra chart offset/rank/card rule after
evaluation. Stop if source recovery/prediction fails, do not extend unchanged
budget. A fitted key is compatibility, not historical or semantic identification.

Record exact corpus/inputs/key/compiler/native/checker hashes, coordinate
convention zero-based/header-inclusive/half-open, all prefix and suffix counts.
Experiments/helpers stay outside core. Current N718codec is small and pinned;
old workspace unused. Run baseline verification after independent audit.

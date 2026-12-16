# One fixed bijective-BWT inverse plus static character readout

Distinct from N315 ordinary cyclic BWT: use standard omega-order BBWT with
nonincreasing Lyndon factorization and all LF cycles retained. Source: Gil/Scott,
https://arxiv.org/html/1201.3077v1 sections4-5, read before implementation.
The HTML has apparent notation/pseudocode typos; use validated mathematical
factorization/omega-order and cycle threading, not blind code transcription.
Every column has a BBWT inverse, so roundtrip/format compatibility is NEVER
evidence that Noita uses it. No creator link or historical key is established.

Freeze ONE model: concatenate engine E1,W1,E2,W2,E3,W3,E4,W4,E5, omit exactly
first symbol per panel, numeric0..82collation, inverse BBWT once, then an unknown
83-token-to-character map (homophones allowed). EN63/FI69 case-preserving letters,
digits, space profiles unchanged from N292. No alternate order, frame, collation,
reversal, rotation, factor order, marker removal or added stage. N315's1026+1
observation/N316rank motivated this after target exposure; no significance claim.
Full1036 sole data/corpus.json loaded; explicit1027input/outputtokens retained.
Singleton66must survive, not be deleted. Raw coordinates0based/header-inclusive/
half-open; decoded indices0based WHOLE-JOINED, with no claimed panel mapping.

Before ANYactual inverse/text fit: exhaustive all1092ternary strings and all
1092ternary columns lengths1..6 forward/inverse roundtrip, including duplicates
and periodic factors. Four fresh homophonic token keys: two per language,
1027characters at fixed27000/29000offsets of last20% of known N292 books, all
preflighted before fits. No coverage/no-double/cycle-count conditioning. Their
BBWT inverse must recover supplied token stream exactly. Eight-start250000
proposal unchanged N06/N282 static fitter;600second between-start cap. Both
plants >=90% decoded-suffix accuracy per language before actual/control admission.
No blind source claim; books and prior passages exposed, only keys/carriers fresh.

Fit selection uses first684decoded characters only;343decoded reserve characters
not used for key selection. BBWT globally uses all input tokens, so this is a
retrospective transductive reading check, NOT a raw held-out forecast. No panel
resets or cross-split4grams. Maximum8fits/16million proposals; no extra seeds,
profiles or budgets after evaluation. Actual/control complete strings reviewed
for coherent meaning; isolated words or score superiority do not count.

Control is the same pinned N242 raw copy/bigram-preserving Euler control, assembled
in identical engine h1 order and inverse BBWT. It preserves counts and raw copies
but not necessarily every decoded statistic or the selected near-cycle shape.
One control is not a null distribution or historical multiplicity correction.
Same fitting budget/model selection for all fits. Failed gate actual/controlUNRUN.

Independent checker: LF by indexed sorting versus cumulative counts; inverse
via separately normalized minimal cycle rotations and descending factor sort,
versus producer global reverse-threading. Forward factors by independent brute
Lyndon recursion on tiny strings versus Duval, omega comparator by periodic
comparison versus concatenation rule. All target/control/plant transforms and
forward roundtrips, source/key/input/model/code/plan hashes and scalarCounter
selectedfit scores/text/accuracy/selection audited. Language model builder shared;
nonselectedrestart maps/proposals not independently audited. No old framework.

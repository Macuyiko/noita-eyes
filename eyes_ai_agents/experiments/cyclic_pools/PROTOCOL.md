# N119: fixed cyclic homophone-pool necessary constraints

Read README/FACTS/CORRECTIONS; ledgerN06/N33/N118. N06heuristicstatic languagefit
found no readabletext but excluded no family; N33Kappamissedhomophonicclocks. No
direct fixed-cycle pool test was located in the family ledger. This is a NEW
conditional model; homophones, plaintext classes and any alphabet are unestablished.

MODEL: partition83cipherlabels into Knonempty fixed disjoint plaintext pools.
Singletons allowed, no maximum pool size or fixed3variants/totalencoder assumption.
On occurrence of a plaintext class, emit its next pool member and advance1around
a fixed cyclic ordering. Arbitrary starting phase and even a DIFFERENTpool order
per panel are allowed; within a panel each pool's order is fixed. No pool changes
within panel, skipped/extra advances, random choices, reshuffled cycles or global
clock advancement on other letters. K<=30is the tested cap, not a known alphabet.
This includes26/27/29/30character caps but does not exclude languages as such.

NECESSARY LEMMA: for any2distinctmembers a,b of one pool, their projection in each
panel alternates (possibly starting/ending with either). Thus if some panel has
two consecutive projected symbols bothaorbothb, the pair cannot share a pool.
Certificate: fullpositioni<j with same endpoint in{a,b}, no member of{a,b}inside
(i,j); named panel/scope. A set of31pairwise-incompatible observed labels requires
>=31pools by pigeonhole, an EXACTconditional cap<=30exclusion. A smaller witness
is a lower bound only; absence of31from bounded search is UNKNOWN, not feasibility.
No plaintext alignment, words, LM score or fitted codebook letters involved.

INPUT/SPLIT: sole data/corpus.json all1036symbols, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Policyh0includesfull[0:n); policyh1retains full[0]unmodeled and analyzes[1:n).
Training h0full[0:floor(2*n/3))688; h1[1:floor(2*n/3))679. First build prefix
certificate without suffix selection. Separately predeclared fullscope graphs
h0=1036/h1=1027diagnosticcan produce exactFULLDATAcertificate ifprefixUNKNOWN;
not a blind prediction. All actual data previously exposed. Nodeseligible in a
scope are only labels observed there. Allpositionszero-based/header-inclusive/
half-open; paircertificate interval[i:j+1), endpoints separately named.

SEARCH/BUDGET: pair graph on<=83labels, incompatibilityedge iff projection violates.
Greedy clique search starts EACHobservedlabel in ascending order; at each step pick
remaining neighbor with highest within-candidate degree, smallest label on tie.
Intersect neighbors and continue until31or exhaustion. Stop when31found; max83
starts per graph. Keep longest/first witness; no DFS/CP/time/poolsize variants or
post-evaluation expansion. Apply same algorithm/budget to actual and controls.
At most68graphs=4scopes*(actual+16fixedN98globalrawrenamings), plus preflight.
No timeout is an exclusion. Keyfitting/language/plaintext recovery NOTattempted.

CALIBRATION before target: exhaustive allsetpartitions ofn1..5, allpool order
permutations, allplaintextwordslength5; true pool pairs must remain compatible,
and any returned clique<=K. Test graphsearch on ALL1099simplegraphs withn1..5
against independent brute maxclique.16fresh full-length mechanical sources:
8perheaderpolicy,K26/26/27/27/29/29/30/30, seeded random positive compositions
of83labels, perpanelpoolorders/phases, randomclasswords, no coverage retries.
Truekeyroundtrip/allpairnecessity checks and no false31certificate. No learnedkey
is needed to validate a necessary-condition contradiction; witness checker uses
rawsource endpoints independently. Tiny/source fullsized tests have their own
known truth, never replace analysiscorpus. Record coverage and allsourcekeyhashes.

CONTROLS:16N98globalbijections fixheaders+66/5 and preserve ALLraw equality/copy/
motif contexts. This graph/model is invariant under those renamings, so control
results are not independent replications or statistical evidence. Re-run equal
greedybudget; additionally transport any actual witness through eachbijection
and independently validate it. Failure to find samegreedyclique on an isomorphic
graph remains searchUNKNOWN, not numericlabel dependence of exactmodel. No pvalue.

AUDIT: separate projection/count-based graph computation, everywitnesspair raw
certificate, coverage/coordinate/header/split/control/rawinput/code/keyhashes,
tinyoracles and mechanical sources. Mutate a pair endpoint, interval and duplicate
witnesslabel; same verifier must reject damage. If a certificate exists, exclusion
names only fixed static cyclic pools withcap<=witnesssize-1 under named policy/
scope. Doesnotexclude randomhomophony, changing pools/orders/phase rules, static
homophonygenerally, deckfamilies or larger alphabets. Ledgerafter; baselineverify
beforebaselineclaim. Cipher and full solvinggoalremainUNSOLVED.

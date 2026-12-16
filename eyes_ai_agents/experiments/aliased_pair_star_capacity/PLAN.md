# Fixed-read pivot pair cipher with aliased output labels

Model: n distinct cards, pivot position0, common read position1. Input selects
j in2..n-1. Emit a fixed label of unordered pair{deck[1],deck[j]}, then update
0<-1<-j<-0. Arbitrary initial decks/resets/input sequences and arbitrary fixed
many-to-one pair-to-label chart; no auxiliary outputs, silent moves, extra
rotations or other mutations. This differs from N637's13cards+5aux: here the
larger pair alphabet itself may be merged into83 labels.

New necessary bound: consecutive underlying pairs are distinct and incident.
Each underlying edge has2(n-2) distinct incident edge neighbours. If observed
label c has degree d(c) in the within-panel undirected ciphertext adjacency
graph, its chart fibre needs >=max(1,ceil(d(c)/(2n-4))) distinct underlying pairs.
Fibres disjoint => sum of these minima <=C(n,2). No random/uniform assumptions.
The14-card case has91 pairs and singleton degree<=24; more than8 labels with
degree>24 suffices for rejection even allowing arbitrary aliases.

Finite budget: compute this necessary capacity for n3..20 on full1036 corpus,
and explicit first0/1/2 cells external framings. No fitting/solver/key recovery.
Record degree witnesses and first occurrences; independently replay every
certificate. A passing bound is not a chart/state witness or minimal construction.

Constructive controls:14-card lex pair-rank mod83 chart (verify all alias fibres
are matchings), and15-card deterministic proper matching-fibre chart merged to
83labels. Proper matching fibres allow unique forward decryption using current
read card, and preserve no adjacent repeated ciphertext. Two fixed seeds/model,
nine panel lengths equal corpus. No rejection/resampling to force coverage.
These physical controls test necessity/codec, not significance or historical
plausibility. Exhaust n3..6 all input words length5 at identity initial deck
(card relabeling transfers arbitrary initial decks), and all3^6 four-card charts
for the exact degree/fibre bound. Four global ciphertext renamings are invariant
checks, not independent null replications. No PT equality, language or header
assumption inherited; full corpus always loaded. Record input/chart/key/code
hashes and raw zero-based/header-inclusive/half-open coordinate conversions.

Before any codec/control execution, add a finite universal-isomorphism check:
for each proper14/15chart,8192 fixed-seed histories of length64 from one common
identity deck, followed by the same input word[0,1,2]. Preserve first reachable
entries producing patterns010 and012 if found. Such a pair is an exact
counterexample to universal preservation of repetition pattern under repeated
input words; failure to find a pair proves nothing. No ciphertext target fitting
or statistical claim. This distinguishes reversible/no-doubles from the stronger
perfect-isomorphism property; aliases need not respect vertex relabeling.

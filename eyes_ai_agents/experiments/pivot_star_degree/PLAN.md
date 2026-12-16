# Common-read-position pivot pair rule: ciphertext-only degree bound

Concrete restriction of N635's common-pivot construction:13 cards at
positions0..12, pivot0, one common read position1. Input j2..12 emits
the unordered pair at positions1,j and cycles0<-1<-j<-0. Up to five other
eye labels form an auxiliary output class. Grant arbitrary auxiliary
updates; use only raw consecutive pair-to-pair outputs with no auxiliary
between them. Output pair labeling is arbitrary but shared. Initial
states may differ across panels. No plaintext equality, numeric chart,
alphabet limit or language assumption.

After a pair input, the surviving readable member of that pair occupies
position1. Any next pair input includes it while the other previous member
is in unread pivot0. Thus consecutive pair outputs share exactly one of
13 identities. One pair has exactly2*(13-2)=22 distinct overlapping pairs.
In the loopless observed temporal-neighbor graph, a pair eye therefore has
degree<=22+5=27 (including all possible auxiliary neighbors). Any eye of
degree>=28 must be auxiliary. Six such eyes would exclude the construction.
Auxiliary updates cannot repair this raw-edge bound. Do not assume the
more general two-variable-read-position pivot rule has this property.

Evaluate raw payload offsets0,1,2 independently, never concatenate panels.
Budget: exact neighbor census and at most six28-neighbor certificates per
framing. If at most five high-degree eyes, leave this test unresolved.
Any full negative needs distinct high-degree eyes and one raw adjacency
witness for every distinct neighbor. These are not independent replications.

Controls: eight fresh target-length physical sources, arbitrary pair charts,
independent initial vertex states per panel, iid inputs over11 star-pairs
and5 static auxiliaries. No coverage/no-double conditioning. All pair-eye
degrees must respect27 and every high-degree eye be a true auxiliary.
Exact input/chart/state/output hashes recorded. Enumerate all two-pair-input
words for card counts3..13 in identity layout; relabeling preserves the
overlap theorem. Graph fixtures: a complete13-pair overlap graph with five
universal auxiliaries attains27; six synthetic degree28 vertices are a
negative counting fixture. Independent checker replays raw witnesses and
regenerates sources with identity-to-position updates.

Full data/corpus.json1036 cells, exposed; payload counts1036/1027/1018 named,
zero-based/header-inclusive/half-open. No key fitting, predictive reserve,
native solver or statistical significance. A negative applies to the star
restriction, not all66-head-pair updates of N635 or the whole pair family.

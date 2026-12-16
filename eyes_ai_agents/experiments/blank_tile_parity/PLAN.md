# One blank, labelled tiles: fixed parity necessity

Hypothesis only: an unknown initial placement of 83 distinct labelled tiles and
one blank on an ordinary rectangular 84-vertex grid. Each ciphertext cell names
the tile exchanged with the blank in exactly one edge move. Panel resets may
be arbitrary. No plaintext or move alphabet is proposed. More generally test
the necessary condition for ANY fixed bipartite graph with one blank, distinct
tiles, exactly one edge exchange per output, no silent moves or relabellings.

After output s, that tile stays at the old blank vertex until its next output t.
The tile changes bipartition colour on each exchange. The blank changes colour
on EVERY move. Therefore consecutive occurrences of any tile require t-s odd.
One even gap rejects this precise model, for every initial layout and choice of
moves. It says nothing against nonbipartite graphs, multiple blanks, silent
moves, rotations, coordinate outputs, or sliding ciphers generally.

Budget: one linear census per full panel, h0 and explicitly external-first h1;
no fitted layouts, parameter search, source/language scoring or budget extension.
Use sole full data/corpus.json (1036 cells); h1 separately covers 1027 cells.
Coordinates raw zero-based/header-inclusive/half-open; record positions s,t and
raw enclosing interval [s,t+1). No cross-panel joins. All data previously exposed;
this is retrospective exact necessity, no prediction split or statistical claim.

Before corpus evaluation: sixteen fixed-seed 4096-step 7x12 walks, arbitrary
initial decks, including allowed undo moves, must obey parity. A three-vertex
triangle physically produces ABA with an even consecutive gap and must FAIL the
bipartite invariant, preserving the distinction from general graph swapping.
Sixteen global bijective raw-label controls must preserve every measured gap
and failure, with exactly the same census and no fitting. These are invariance
controls, not null samples or significance. Independently recheck all raw gaps
and fixture moves using inverse tile positions. Record corpus, fixture initial
key, plan and code hashes. A passing trace is necessary only, not a key witness.

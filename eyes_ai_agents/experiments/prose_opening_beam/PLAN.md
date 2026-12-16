# Million-path opening gate

Test the proposed left-to-right opening beam, first 80 E1 body cells, prior
to fitting the other panels. One known alphabet (` space,a..z`, space at
zero), external raw 0, supplied stride 37, unknown common 83-permutation.
The candidate trigger set is every X, A o X and X o A in N1170. A path is
one distinct plaintext prefix, admissible if at least one action and deck
work. Rank by summed integer log language likelihood alone; no reward for
number of keys, no dictionary restriction. All Eyes data are exposed.

Use the cached normalized Holmes book for a smoothed character 4-gram.
Two independently seeded common decks, seed 118301/2, Mongean and
inverse-after-rotation respectively, encrypt nine length-matched passages
of continuous English Grimm prose drawn at word boundaries from the
interior 10%-90%. Match copied E1/W1/E2 initial 24 body characters and
the second opening group as in the Eyes. Never consult reserve W4/E5 to
select candidates. Same LM/budget for an additional globally relabelled
fixture: with arbitrary deck this must give identical results (invariance
control, not independent significance). No source passage lookup.

First test a sufficient falsifier. Starting at the true prefix, grow
feasible alternatives under the generating action, retaining only paths
that score strictly better at every depth after first differing. If the
true path survives a top-B beam, every such path must survive too, by
induction, even with the other actions available. B such alternatives at
one depth certify loss. Use B=1,000,000 and expand through depth 80;
the truth is used to verify failure, never to claim blind recovery. Save
counts at each depth. Check feasibility independently by literal deck
transport. Test bound logic against small explicit blind beams.

Both fixtures must retain the true E1 opening through 80 to advance. A
certificate stops that fixture and closes the target gate. Absence of
a certificate isn't success: in that case try a pooled-action blind beam,
up to one billion proposed children per fixture, capped runs UNKNOWN.
Only on joint success extend the frozen search to seven panels and require
predictive synthetic recovery on the two others before target fitting.
Hashes bind all sources, generated control keys, and results. This tests
opening-first ordering, not joint cross-panel scoring or all language models.

# N92: exact reachable-alphabet span of fixed insertion updates

Freeze before computation. Motivated by all four N91plants' incomplete training
raw coverage, not permission to rewrite their failure or replace seeds. Model:
one shared reset initial n-card deck, fixed insertion k, fixed nonempty selector
set S, emit selected card/remove/reinsert. Center identity may be allowed or
forbidden. No copied-word, cap, key, plaintext, PRNG or language assumption.

Theorem to check/prove: with I=[min(S union{k}),max(S union{k})+1), updates
touch only I, leaving outside cards fixed and never emitted. Conversely the
cycles for active selections all contain k and their union is I. Their generated
permutation group is transitive on I: intersecting transitive cycle orbits merge.
Inverses are finite positive powers, so every card initially in I can eventually
reach an active slot and be emitted by a finite allowed word. Thus reachable raw
alphabet is EXACTLY the initial deck slice I, not merely an upper bound. Empty
S emits nothing and is handled separately, regardless center position.

Consequences are model-conditional, not Noita mechanism facts. If one shared
key emits ALL n labels across any number of resets, I must be the full deck.
For interior k,0and n-1must both be active. At k=0only n-1is forced, at k=n-1
only0is forced. No claim that every panel/finite random schedule visits all
reachable cards. Different panel keys can invalidate the union-across-panels
deduction and are outside that consequence's scope.

Question/falsifier: does the general proof hold exhaustively in small degrees,
and are N91's missing labels structurally unreachable or finite-sample misses?
Audit actual full/body and full/bodyprefix raw coverage only to derive any
necessary endpoint condition. No search/key/letters/suffix fitting or actual
bank guess. First/header convention remains unknown.

Budget: EXACTLY all642(n,k,S)cases for n1..6,all k,all S includingempty. Exhaust
the finite permutation orbit from identity, record all emitted labels, orbit
size/hash and first explicit emission word for each reachable card. No state
cutoff claimed as exclusion; parent120wall for whole pass, stop/error otherwise.
No native cipher solver, unbounded group package, old framework or refit.

Controls/recovery: each actual orbit must match the proposed band exactly,
including identity-only/empty/endpoint/full-support cases. Independently enumerate
inverse-position orbits, replay every saved emission word, compare exact orbit
hashes and verify every transition leaves outside positions fixed. Known-key
N91sources are supplied diagnostics, NOT recovery. Record their maximum reachable
alphabet, full and training observed subsets, structural vs finite missing
labels, and exact key/source hashes. Include all4originals and4transported
controls; same theorem and checking budget, preserve all earlier failures.

Sole actual analysis corpus full1036SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Inspect all1036for full coverage; body1027is explicitly full[1:] each panel,
fullprefix946=full[:-10],bodyprefix937=full[1:-10]. These are descriptive source
coverage/necessary-model deductions, not held-out prediction or suffix scoring.
All data previously exposed; coordinates zero-based/header-inclusive/half-open.
Record exact inputs/code/keys/results; independent checker imports no producer.
Ledger/reviewedmanifest/verify. No historical key, language, plaintext or solution.

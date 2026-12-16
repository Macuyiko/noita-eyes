# N67 — exact pinned bipartite-hole obstruction for the unchanged free clock

## Model, new distinction and falsifier

Same N30/N61family, not a new generator: arbitrary shared bijection q:raw83->Z83,
arbitrary synchronous phases K[t], common reset, ordinary first symbols, and
(q(c_m[t])+K[t])mod83in[0:30). No plaintext equality, language or source assumption.
The mechanism/window are hypotheses, not ciphertext facts. Preserve N31invalid
budget, N32failed prediction, N61/N62UNKNOWNs and N66failed recovery unchanged.

For prefix co-column graphG, labels occurring together must have wheel distance
at most29. Normalize q(0)=0by translating qand K. The12labels at positions0..11
and13labels at41..53have all cross distances30..53and hence NEVERco-occur.
Thus complementHofG(excluding self edges) MUSTcontain K12,13with raw0in its
12side. More generally a+b=n-2L+2with Apositions0..a-1/Bpositionsa+L-1..n-L.
All nlabels remain variables, even if unseen. This couples ENTIREopposite sets,
not N61's separate two-anchor matchings or another root/iteration of that test.
We test root RAW0ONLY, predetermined, not the best root after outcomes.

An exhaustive absence of that pinned hole refutes EVERYq/Kin the exact model.
A hole proves only the NECESSARYgraph property, not full clock compatibility,
plaintext, or the historical key. UNKNOWNbudget/interrupt is not exclusion.
Falsifier: a valid true clock loses its supplied hole, exact tiny hole oracle
disagrees, unsafe pruning, graph/source mismatch or bad full witness =>INVALID_TEST,
no actual test. Do not change root/a/b/L/pruning/budget after outcomes.

## Frozen exact decision and work bound

Construct Gfrom688prefix cells(firstfloor(2n/3)per panel), joining distinct raw
labels in EACHoriginal zero-based column. H[x]=all83labels exceptxandGneighbors.
Seed Awith raw0, common B=H[0], candidate Aremaining allother labels.
Need11additional Avertices and13Bvertices, all disjoint automatically via H.

At EACHrecursive state(candidates,B,need):
1.Count/check node budget BEFOREentering it; increment ONCEif entered.
2.If need0, return lexicographically first13Bif available.
3.Prune if |candidates|<need or |B|<13.
4.Filter candidates to vertices with >=13Hneighbors inB; filter Bto vertices
  with >=needHneighbors in candidates. Repeat these TWOsteps in that order to
  a fixed point, checking cardinalities. This is a safe bipartite-core bound.
5.Branch inclusion of an Avertex in increasing numeric order, passing ONLYlater
  surviving candidates and BintersectH[v], need-1. Covers all sorted Aextensions.
  Return first SATwitness; if any required unexplored node hits cap returnUNKNOWN.
  Return UNSATonly if EVERYremaining branch is proved impossible.

At most1000000entered nodes per full dataset, same pruning/order/cap everywhere.
Record tests, pruning/branch counters, exact state/outcome transcript SHA256,
and SATsets. No native solver/time/conflict cap, root variant or favorable a/b
selection. Original writers refuse overwrite. A complete independent replay
with literal sets/explicit complete branching verifies every exclusion and
transcript/count. Counter exhaustion is tested; it never becomes UNSAT.

## Pre-actual oracles, positive checks and controls

Seed(role,i)=first4SHA256bytes big-endian of N67|2026102967|role|i masked31bits.

-128tiny Hgraphs:n4+i%5,a1+i%(n//2),b1+(i//4)%(n-a),root0.
 Random(seed('graph',i)) includes each unordered edge with probability.5.
 Exhaust ALLdisjoint pinnedA/Bsubsets; compare SAT/UNSATand returned witnesses.
 Include all counts/certificates; fixed budget1000000so finite tiny completion.
-64small known-clock fixtures:n7ifievenelse9,L2/3respectively;
 a=floor((n-2L+2)/2),b=n-2L+2-a. Random(seed('small',i))draw q=sample(n),
 Ktable21uniformphases, two rows lengths20/21. Slots uniform0..L-1excluding
 at mostone that repeats previous raw output. Trueqhole transported after
 normalizing q(0)=0must validate; independent direct-phase replay all cells.
-32fresh full1036cell positives:Random(seed('positive',i))draw q=sample83,
 Ktable137uniform0..82; canonical panel order/lengths. At every cell choose
 uniformly slot0..29excluding at mostone previous output, emitq^-1(slot-K[t]).
 No key/coverage retry, no replacement or discarded cells. Require ALL32
 pinned-hole searches SATwithin cap, independently check every returned hole,
 supplied normalized-qhole, complete physical replay and source/key hashes.
 These calibrate this finite necessary decision, NOTfull unknown-qrecovery.
-16global raw renamings of positive0, transport its q/root hole with raw0gauge
 renormalized. Validate geometry/source graph/hole; no extra search/fit claim.
-Budget0/1/7/8fixtures from a frozen tiny complete bipartite Hn7with
 parts[0,1,2]and[3,4,5,6],a3,b3and an empty H; actual node counts/stops retained.
 Negative fixtures reject wrong graph/source edge, overlapping/missingroot/bad
 hole, lost Aordering, changed dimensions, wrong budget/UNKNOWNasUNSAT.

Only AFTERALLgates, test canonical target and SAME16N44context/count/equality-
preserving controls(all534pinned contexts, panel/split histograms, no doubles).
Each gets EXACTsame1000000node rule. Source-controls have historical suffix
exposure through fixed construction; no significance or positive cipher evidence
from common rejection/survival. No source, language, key fit, Internet request.

## Audit, coordinates and full objective

Independent checker imports no producer: literal original columns/sets, Hgraph,
brute tiny subset oracle, safe-filter witnesses and exact exhaustive search
replay/counters/transcript, original-source positives and supplied/returnedholes,
every source/control/code/key hash and n83/L30/a12/b13/root0/budget scope.
Separate same-agent code, not independent human review. A SATnecessarywitness
is not q/K, and even a refutation would be a scoped family exclusion, not solution.

data/corpus.json sole analysis corpus FULL1036cells SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Positions zero-based/header-inclusive/half-open;688prefix constraints/348suffix
unused by new test. All target data previously exposed; no untouched holdout.
Add scoped ledger/onlyreviewedmanifest/verify.py. Actual mechanism/key, meaningful
all-nine plaintext and independent distinguishing validation remain the required
full active objective. Do not close it for a hole witness/exclusion or green audit.

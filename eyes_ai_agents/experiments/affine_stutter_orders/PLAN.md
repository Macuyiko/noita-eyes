# N675: exact affine cycle inventory and stutter-period consequences

Same conditional common-conjugate AGL(2,9) grid81 plus two separate extras,
four corrected trimmed word hypotheses, raw zero-based/header-inclusive/half-open
coordinates from N674; all1036 corpus cells loaded and previously exposed.
No language/alphabet/key-order fit, no new plaintext equalities or history key.

Exhaust all full affine cycle TYPES over F9^2. Enumerate all5760 invertible
2x2 matrices. For rank(I-A)=2 every translation is conjugate to0. For rank1,
translation classes modulo image(I-A) have0 and one nonzero representative,
the latter equivalent under scalar matrices commuting with A. For A=I use0
and a nonzero translation. Thus6471 representatives cover all466560 affine
elements. Verify the conjugacy coverage independently. A partial permutation
can extend to a type iff its closed cycles consume available equal-sized cycles
and its open-chain vertex lengths pack into the remaining cycle capacities;
unused labels fill remaining capacity. Test exact packing on all small partial
permutations and all cycle types n3..5 before target.

Inventory types with9 fixed points and a moved three-point chain imply stutter
order3,4,8 only. For each of N674's84 surviving axis/extra cases, test all3
orders (252 branches). Complete any known nonstationary chain of exactly d
vertices into its forced d-cycle; reject any conflicting closed cycle/path.
Order3 adds20->51 in actual data. Other additions, if any, must follow the
same rule. Re-run frozen geometric closure only if entries changed; otherwise
reuse the existing independently checked fixed point, no unchanged iteration.

Then search relative-map words/inverses, freely reduced, length<=8, at most
50000 retained(map,last) states/5seconds per branch. Partial compositions are
strict, never complete open paths without an explicit period assumption. Prune
domains<5 ONLY after exhaustively checking all closed-cycle/open-chain component
signatures with<=4 known edges have an affine completion. Check every retained
map against the EXACT inventory via cycle/path packing, not group-order alone.
Deduplicate states; distinguish bounded depth from exhausted state space. Whole
batch600 wallseconds checked between branches; caps/unstarted UNKNOWN, no exclusions.

Falsifier per branch: independently replayed >9-point line, impossible forced
period, or word partial map with no inventory type completion. Exclude family
only if every252 branch is certified negative. Surviving necessary tests never
mean coordinate embedding, cipher witness, key or plaintext. No predictive split
or native optimizer; all data already exposed.

Controls first: all small partial-permutation/type packing oracles;24 tiny
word-search cases versus direct reduced-word enumeration; a two-involution
negative whose product has forbidden3-cycle type. Reuse8 exposed N674 known
F9 controls at their true axis/period: new edges and any words checked against
known affine geometry, no false obstruction. These are soundness tests, not
statistical nulls or fresh cipher recovery. Independent audit rederives corpus
maps, inventory coverage, packing/search results, period edges and geometric
certificates. Record all input/code/plan/prior hashes; ledger and baseline verifier.

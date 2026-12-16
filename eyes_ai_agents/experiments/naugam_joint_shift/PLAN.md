# N865: joint unknown shift/root with constant emitted-card destination

Model p odd,K=(p-1)/2, read0..K-1, emit cardc at h, swap h/h+D, rotate rightS.
Global S unknown0..p-1; D=(K-S)%p, same arbitrary root resets per panel.
This is the full normalized maximum universally-no-double family N864,
not one selected D/S. No plaintext equalities, language, cribs or known root.

New circuit: track binary POSITIONS of only future-observed cards, exact
prefix tree. Rotate positions q_a=pos_a+S modp. Emitted card goes to y=h+K
(no wrap). Other card goes to w=h+S iff q_a=y, else q_a. Root permutation
preserved. Exact future-liveness removes unused positions without changing
physical keys. N826 had fixed D/S+word ties; N835 fixed D/S SMT/DAG. This is
unknown shared S and constant-destination specialization, no old framework
dependency. Parent read-domain and stored-position range constraints retained.

Before substantial fitting: exhaustive modular arithmetic and tiny full
root/ALL-S physical oracle vs complete native projected SAT models. Include
valid S0, nonzero S and adjacent-double negative. Every feasible tiny root/S
valuation satisfies ALL gates/clauses; invalid cases cannot be witnesses.
Native pinned Painless SAT/UNSAT/SAT preflights. Independent checker uses
literal deck arrays, all encoded live positions, full unprojected physical
decks, range/one-to-one/output/inverse-input checks.

Recovery gate: immutable exposed N848source848000 root/words atp29K14,S2,D12;
second848001 root/words reencrypted S5,D9. Same261training/87reserve each,
exact source cuts/full348 lengths, all29 train labels14heads checked. First
SAT model frozen before parameter/root/head/reserve evaluation. Both get one
120native180outer16Kissat4/Horde/16CPU32GiB default-diversification call.
No parameter/seed/options sweep, hints, extra model selection or retries.
Stop on first failure to find any physically valid SAT training key; second
then UNRUN. Exact source recovery/all reserve reported separately, not
required to establish existence capability. N857's old strict gate unchanged.

Known full valuation/all clauses/all physical states checked BEFORE fitting.
Only CNFs in read-only native mount, no key/S/heads/schema/certificates.
Gate falsifier: UNSAT on a known-positive CNF means error; UNKNOWN fails
capability, not cipher exclusion. This gate does not establish83-card scaling.
Full83 planted recovery and actual family fitting require separate frozen plan.

All1036 sole actual corpus cells loaded/hash checked, not fitted/substituted.
Coordinates raw0-based/header-inclusive/half-open;29bench split explicitly
synthetic. All reused source data/keys previously exposed, diagnostic not blind.
No target forecast/statistical p-value/language/historical-key claim. Record
exact source/root/input/S/CNF/code/image/binary/log hashes, actual launched
worker/search counters/resources/terminal inspections, independent audit,
append-only ledger and baseline verification. Existing N864 classification
and N858..N863 native negatives remain unchanged.

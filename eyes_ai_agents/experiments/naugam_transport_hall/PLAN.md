# N669: physical-position quotient and occupancy propagation

Conditional Naugam model: p83,D33,S8,K41, common arbitrary reset deck,
read h,swap h/h+D,rotate rightS. Raw0 external, retained t=raw t+1.
Full1036 corpus,1027 retained cells, all nine panels; three primary trimmed
input-word hypotheses from N667, with untied entries. No language/alphabet
selection, parameter scan, key fit or revised equality policy.

Build shared ciphertext-prefix tree. The observed partial card bijection
through each hypothesized common input word identifies physical positions at
frames1..L, exactly as N667. Union those state/card variables. At every state,
all still-live cards must have distinct positions. Add necessary per-card
transitions: selected card h<K moves to h+D+S; another card at a either moves
to a+S or, if a is a possible partner, to a-D+S. These are relaxations until
actual partner choices are coupled. Intersect constraints sharing an ordered
pair of quotient variables; for a self-pair require the diagonal. Alternate
binary arc consistency with exact matching/SCC AllDifferent edge filtering.
This extends N667's separate trajectories and adds no plaintext assumption.

Falsifier: empty quotient domain or a state without an injective matching.
Emit a deterministic replay trace/hash and identify the first failed constraint.
CONSISTENT proves this relaxation only, not a physical key or recovery. No
native timeout or negative calibration is an exclusion. If no contradiction,
do not turn domain products into key bits or enumerate guessed plaintext.

Correctness controls, all already exposed: existing N667 12 tiny fixtures,
enumerate all30,960 initial decks and preserve every base-valid key. Independent
matching-filter micro-oracle: all nonempty-domain square graphs up to n3 plus
rectangular n2,m3, compare every supported edge with all injective assignments.
Known full physical source668000 and667000, same topology/word hypotheses,
same propagation budget; all known physical positions must survive. These
controls test soundness, not identification; no fresh predictive recovery claim.

Budget:600 wall seconds per propagation call, fixed-point or INCOMPLETE with
no exclusion. Controls first; only then full actual. No search/selection, so no
training fit; entire already exposed corpus is evaluated retrospectively. Add
independent literal-position replay and proof checks if any contradiction.
Record input/key/helper/code/plan hashes and ledger. No old executable dependency.

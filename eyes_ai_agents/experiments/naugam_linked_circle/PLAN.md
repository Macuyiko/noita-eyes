# Ciphertext-indexed linked-circle recovery for Naugam

New representation, not a repeat of N668's physical slot array. For D!=0 over
prime p, normalized position q=D^-1*physical_position mod p turns swapping
i/i+D into swapping a known emitted label c with its clockwise neighbour.
Remove global rotation; at depth t, legal physical head is (D*q(c)+t*S) mod p.
Maintain arrays position[label], next[label], previous[label]. Each output label
is a known constant, and updates touch its neighbour links and two positions.
Only initial position labels are AllDifferent; list/position invariants follow
from initialized inverse links and exact adjacent transpositions.

Scope frozen: p83,D33,S8,K41/common arbitrary initial deck. Raw0 external;
all1036actual symbols loaded,1027payload symbols explicitly retained. No H1/H2/
H3/H5 or other PT ties, no language. Shared ciphertext prefixes share exact
states by deterministic local decoding; this is safe trie folding, not PT crib.
This scope differs from N666-673's additional word ties, so do not claim causal
speed comparisons. Other parameters/K37 are untested here.

Budget/gates: two positive n5 and n7 oracles plus one no-double negative each,
all initial keys exhaustively checked; tiny native5seconds/oneworker. Then two
fresh p83 sources805000/1 using the full payload's shared-prefix topology:
distinct random heads for sibling edges, direct assignments/no optimizer or
resampling, random initial decks. Require all83labels full,>=82in training,
all41heads in training; otherwise stop. Fit floor4L/5payload prefixes,817 cells,
reserve210. The first unknown key is frozen, then any consistent training-only
injective source-head renaming is frozen before predicting reserved CT from
withheld source inputs. Stop large stages on first failed recovery/prediction.

Each large fit gets30native seconds,16threads,4096MB solver limit, no hints/
retries. Save full SMT formula, native statistics/build/native timing and status.
UNKNOWN is not exclusion. If both sources forecast all reserve, fit actual and
N770control770000 under identical budgets/split/selection; freeze first keys and
test reserved legality/replay. SAT training alone is not a recovered key.

Sources are explicit synthetic payload fixtures; full source topology was
conditioned on already-exposed actual data, not a blind historical holdout.
Independent source physical forward/inverse and linked-position replay must
agree at every step. Ground every saved SMT assertion using independently
computed known-key source/tiny state arrays. Record corpus/keys/input/formula
hashes and zero-based/header-inclusive/half-open raw coordinates. Ledger and
baseline verification afterward. No unchanged longer retry after a failed gate.

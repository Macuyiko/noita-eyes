# Distance-two ciphertext-return propagation

Fixed model: p83, D33, right S8, K41; emit before swap, common arbitrary
initial deck. Derive and exhaustively validate the necessary/sufficient local
head relation for three outputs with equality pattern ABA (A != B). This is a
local relation only, not a full-key witness. No plaintext language assumptions.

Apply generalized arc consistency to these ternary relations, common ciphertext
prefix input identities, and optionally the three original N673 trimmed-word
hypotheses. Convert these explicitly to raw intervals:
E2[40:71) = E2[75:106), E4[58:90) = E5[59:91),
E4[69:102) = W4[72:105). No entry equality or additional isomorph is imposed.
Inspect both raw-first-included and raw-first-external frames of full corpus;
no truncation. Coordinates raw zero-based/header-inclusive/half-open.

Budget: finite 41^3 literal transition preflight, deterministic domain closure,
no SAT/CP search or parameter/seed fitting. Falsifier: empty domain conditionally
rejects this fixed model/policy; nonempty domains do not prove compatibility.
Controls: exposed full source673000 (external frame) and a new source832000
sharing the actual external prefix/three-word input topology, with physical
encryption and all true inputs required to survive. This tests soundness, not
recovery or significance. No holdout forecasts: all target structure was exposed.
Do not launch another full unknown-key solver run merely because redundant
constraints exist; first report how much actual domain reduction is obtained.

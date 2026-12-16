# Does the first cell check the remaining panel?

Hypothesis: the first trigram is a numerical checksum, not encrypted text or an
initial-state instruction. For body x=full[1:n], let H_r start at0 and update
H <- r*H+x_i mod83. Test the whole finite family

header = A*H_r + B*r**len(body) + C*len(body) + D (mod83).

r,A,B,C,D range over ALL0..82. This includes ordinary sums (r=1), last-value
rules (r=0), polynomial rolling hashes with arbitrary initial state, input
scale, per-step constant and final affine conversion, plus a length term.
It does NOT include arbitrary relabelings as extra fitted keys, CRC32/XOR hashes,
checksums of unknown plaintext, other moduli, nonlinear states or key-seed roles.
Numerical meaning of canonical labels is a hypothesis. No reversibility required.

Budget: all83 r, with exact linear elimination over A,B,C,D, once per dataset.
Fit six complete panels E1,W1,E2,W2,E3,W3; freeze the free-zero canonical solution
for every feasible r before predicting E4,W4,E5. Retrospective split: ALL data
have been seen previously. No unseen forecast or plaintext claim. No suffix
selection, restarts, extra checksum algorithms or framing changes after results.

Falsifier: an exact training contradiction for every r excludes this family
for the actual nine headers/bodies. A chosen feasible representative failing
evaluation would NOT exclude an affine solution family with free coefficients.
Every contradiction must carry a six-row linear-combination certificate.

Recovery before target: eight planted header sets using unchanged actual bodies
and r=0,1,2,31,37,41,67,82 with fixed seeded coefficients. True r must be
training-compatible and its frozen representative predict all3 evaluation
headers, without requiring nonidentifiable coefficients to equal the plant.
Controls: eight seeded GLOBAL label permutations, applied to every cell of the
full corpus. These preserve all counts up to relabeling, equality patterns,
copies, first/body boundaries and relative positions. Apply identical all83 r
fit/evaluation budget. No positive significance claim is planned from controls;
any target-specific witness would require separate evaluation and explanation.

Sole actual corpus data/corpus.json, all1036 cells; body1027 plus9 first cells.
Canonical zero-based header-inclusive positions, body starts at full1. Record
exact input/code/plan/control-key/plant-key hashes. Independently recompute H by
explicit power sums and check every contradiction or witness/prediction. Stop
on gate failure; UNKNOWN is not an exclusion. Add concise ledger result.

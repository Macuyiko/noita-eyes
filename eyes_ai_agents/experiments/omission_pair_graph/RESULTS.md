# A complete nominal reading map must form one Euler trail

This is an exact constraint on the previous-output omission MODEL, not an
observation establishing that model for Noita. N299/N300 learned two candidates
per symbol without a shared order or adjacency constraints. Their finite
failure does not exclude omission. This diagnostic asks whether their complete
nominal pair maps can come from ANY order and rank map, allowing each pair's
orientation to vary. No language model, alphabet-size cap or fitting is used.

## Necessary and sufficient condition

Let C=(c0,...,c82), F=(f0,...,f82). The nominal unordered readings of ci are
{f(i-1),fi} for i>0. For c0 they are {l,f0}, where l is an arbitrary candidate
for the lower branch that is never used at the top card. Model every card as
a distinct undirected edge joining its two candidate characters; equal
candidates make a loop, contributing two to the degree.

A physical order would traverse those edges in the vertex sequence
l,f0,f1,...,f82. It uses every labeled edge exactly once. Therefore all active
vertices must belong to one connected component and the number of odd-degree
vertices must be zero or two. Conversely, any such Euler trail supplies an
order C and a rank map F by reading its edge labels and successive vertices.
Then each interior card's two nominal readings are exactly its edge endpoints;
the first card's other endpoint is the unused lower candidate. This constructs
a witness and proves sufficiency. Open trails MUST be allowed: imposing all-even
degrees would incorrectly restrict valid linear-order representations.

The statement concerns complete nominal pair maps, including unobserved
candidate entries. Rejecting a fitted pair map does NOT reject its decoded text
under some other map with repaired unused candidates. Passing does not enforce
the branch choices made by a relaxed Viterbi decode and does not identify the
original order or plaintext. These qualifications are essential.

## Retrospective census

The frozen input list consists of all32 N299 saved restart-best maps and all64
N300 end-sweep maps, with their eight selected fits marked separately, plus
the eight corresponding true synthetic pair maps. No maps were added after
evaluation. Input maps, prior result files and selected indexes are hash-bound.

- **All96 fitted maps fail**: each has4–20 odd-degree character vertices.
- Consequently all eight selected maps fail, even with arbitrary orientation
  of every pair and arbitrary shared order/rank map.
- All eight true synthetic maps pass. Constructed Euler witnesses reproduce
  their nominal pairs exactly, and physical omission decoding of all8288
  synthetic cells remains inside those pairs. It is not required to match
  their original plaintexts; witness compatibility is the only conclusion.

This identifies a hard constraint omitted by the relaxed learners. It supplies
a cheap candidate-map rejection test and a constructive representation for
future inference that retains global key structure. It does not demonstrate
that adding this condition will recover readings, make any claim of statistical
rarity, or justify another unconstrained optimizer budget increase.

## Verification

Before the census, all1554 labeled tiny pair graphs (1..4 cards, three character
values) are compared with exhaustive card permutations and first-edge choices.
Explicit open path/closed triangle/disconnected loops/four-odd star fixtures
protect the scope. A separate checker enumerates all360 corresponding vertex
words and their edge-multiset signatures, reproducing all1554 classifications
without importing producer code. It independently computes degrees and BFS
components rather than the producer's union-find, checks every source map and
negative parity certificate, all eight positive C/F witnesses by direct ranks
rather than list deletion, all8288 physical decoding memberships, all104 edge/
character renaming invariances, and input/key/code/plan/prior/corpus hashes.
All pass. These invariances are not statistical controls or independent replicas.

No actual Eyes key or plaintext is supplied or fitted. The sole full corpus is
loaded/hashchecked unchanged, with1036 cells and the documented raw zero-based,
header-inclusive, half-open coordinates. Synthetic input cases and JSON-list
indexes are separately named, not substituted for the analysis corpus. This is
a post-exposure structural audit, with no holdout, significance or historical
construction claim. No language, mechanism or solution is established.

Result SHA-256: `d06fdaa3979a91f0308a83cba88a517433ac7bf9bf87143b339fc3fcc03ffd5c`.
Checker SHA-256: `a38d513c3f5c26b2086f51569ab94e7e9cb0f519a3aeae51b58b61ee0cf96d88`.
Reproduce: `uv run --no-project python -B experiments/omission_pair_graph/check.py`.
Complete negative certificates and positive key witnesses are in result.json;
check.json binds the independent audit.

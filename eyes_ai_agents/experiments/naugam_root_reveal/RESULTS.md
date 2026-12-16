# How much of a Naugam starting deck does a solver need?
 
On the previously exposed N826 planted source, 16-worker Painless recovered the exact starting deck with 12 random cards hidden. The winning worker reported at 55.27 seconds. Literal deck replay reproduced all 360 reserved ciphertext outputs. The 32- and 64-hidden cases reached the 60-second limit without a model. This is one nested ordering on one source. A general recovery threshold and actual Eyes key remain unknown.

## Protocol

Fixed 83 cards, D33, right shift 8, read window 41, one common reset. Retain N826's three trimmed word hypotheses, six training panels (667 cells) and three reserved panels (360 cells). Raw offsets are zero-based and header-inclusive. In this model raw cell 0 of each panel is external, with 1027 retained cells in total. Each training CNF is the same archived binary-position circuit plus seven unit clauses per revealed card fixing its exact starting position. Shuffle label IDs with Python seed 1006, hide the first m, reveal the remainder. The starting deck, draws and evaluation data were previously exposed. The reserved rows did not enter the solver. No actual Eyes fit was attempted. Source, circuit, corpus and exact input hashes are in audit.json and result files.

First freeze random 32/64 hidden, 16 workers and 60 native seconds each. The follow-up 12-hidden calibration used the same settings after a direct physical search succeeded there. Each SAT result requires literal clause checks, full physical training replay and forecasts from supplied reserve inputs. The known planted assignment satisfies every base clause and every supplied pin, independently verified by check.py. A timeout supplies no exclusion. The source key used to supply the oracle positions is unavailable in the puzzle.

## Direct physical comparison

Represent each slot by its starting slot ID. At the first unassigned ciphertext card in each training panel, the permissible root positions are the remaining IDs in the current read window. Intersect these sets across panel frontiers for the same card, choose the smallest set, and branch. Every known card forces a swap and rotation. Enforce the word ties as soon as both decoded heads become available. Exhausting this tree covers every completion. The script agrees with independent literal permutation enumeration on 125 small fixtures.

| Random cards hidden | 4 | 8 | 12 | 16 | 20 | 24 | 32 | 64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nodes visited | 6 | 49 | 1103 | 5000 | 5000 | 5000 | 5000 | 5000 |
| Outcome | unique | unique | unique | capped | capped | capped | capped | capped |

Each unique deck equals the exact planted deck. No candidate was found in the capped random cases. In a separate exploratory comparison, rank revealed labels by summed reciprocal first-appearance depth across training panels. With 16 hidden and the same 5000-node cap, the exact deck was found, with uniqueness unresolved. At 12 hidden this ordering took 1290 nodes. Neither ordering returned a deck at 20, 24, 32 or 64 hidden under this cap. These paired observations cannot establish a general ranking.

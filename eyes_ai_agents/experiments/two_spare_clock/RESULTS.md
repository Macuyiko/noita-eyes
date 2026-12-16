# Two unread spares chosen by a repeating clock

An input reads an active card, swaps it with the spare specified by the clock, and then a fixed shuffle permutes the active cards. Both spares are unreadable and stationary. Every panel starts from the same deck. All active positions can be selected for the existence tests. Common clock phase means resetting the clock to the same phase for every panel; private phases change the spare choice only. Headers are either ordinary inputs or external followed by a reset. All target data were previously exposed; this is full-data compatibility, with no plaintext assumptions or held-out test.

| Clock reset | Exact shortest nonconstant period | Construction |
|---|---:|---|
| Common phase | 28 | Full physical common-deck witness, identity active shuffle |
| Independently chosen panel phases | 6 | Unique cycle AABABB up to rotation and interchanging spares; full physical common-deck witness |

Both minima hold for each framing, respectively all 1,036 and 1,027 cells. Witnesses use all 81 active read positions. In particular these positive examples do not establish a 37-input cipher. The negative bounds do not depend on the active shuffle or read-window shape.

## Why ciphertext alone restricts the clock

If a card is emitted at t and next seen at u, the spare used at t must be used again strictly between t and u. This is independent of all other cards. Let b be the last tick in one run of spare A and let the following run of B have length e. A is next used at b+e+1. Consequently e may be at most the shortest observed return gap beginning in phase b minus two. Ordinary same-colour interior ticks release their cards at the next tick. These conditions cover every return because all panels have no doubles.

The common-phase test places an even number of change points around the clock using these bounds, checking every period from two to the first survivor. An independent Boolean solver directly encodes both signs of every return condition and verifies the entire negative range. A separate run enumerates 834 release-compatible common-phase period-28 words after fixing phase zero to A, in each framing. Initial holdings can introduce further conditions. We chose one schedule and constructed the full physical key. For private phases we exhaust every binary word through length six, testing all phases in every panel. Only 12 oriented words of length six survive the return test; they are rotations and spare-name swaps of one cycle. A single common initial layout with legal per-panel phases supplies the positive witness.

The common-phase impossibility below 28 also applies to schedules over more than two unread spares if the schedule uses at least two different spares. Merge all but one used spare into one class. Reusing the true spare before each return implies reusing its class; a nonconstant schedule of period no greater than the original remains. This extends the lower bound only.

The initial eight-phase full-word screen had zero release-compatible target schedules, so the planned H3/H5/H1 test never reached the target word stage. Its planted control with all three trimmed ties passed at the true five-phase schedule and initial holds. A preliminary executable failed on an empty component; the corrected run completed both framings. A tiny generic control with adjacent doubles exposed a missing guard in the boundary method; the guard was added and the negative/positive claims checked independently. A further 120 random tiny release tests agree with direct physical return checks and Boolean satisfiability. All final witnesses re-encrypt their entire corresponding rows. Hashes of sources, inputs and keys are in result.json. Coordinates zero-based, header-inclusive, half-open; external rows start at raw 1.

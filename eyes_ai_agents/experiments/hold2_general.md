# N2250. Two shifts, arbitrary input positions

Common reset at raw 1 as in N2249. Nine exposed panels, zero-based
header-inclusive [1,end), no prediction split. No assumed layout, plaintext,
language or class partition. We drop all 60 weak matches for the walk bound,
so it also holds with them. K counts distinct input positions. The first
read is common. Name active slots by occupants just after this read, then
absorb the common phase at raw 2 into their unknown coordinates. Swapping
the emitted card with the spare identifies the static slot of every later
read, giving 1018 reads of 82 slots and 917 distinct prefix nodes.

## Why the strong projection stops

The largest divisor of 82 giving the same phase advance for both choices
is gcd(82,b-a). The half-turn pair has modulus 41. The 83 remaining
representatives have modulus 2 (42 pairs) or 1 (41 pairs). This also
exhausts deterministic quotients of the full circle obtained by identifying
the two possible successors of every position, since that identifies
every x with x+b-a. It does not rule out more context-dependent invariants.
The tie-based interval/clique probe (hold2_bound) gave at most 7.
The separate parity-only probe (hold2_par) was exploratory.

## Exhaustion

For each candidate padded set H, a read at phase r requires its static slot
coordinate to be in H+r. A return after l steps requires H-H to contain
l*a+m*(b-a) modulo 82 for some m in [0,l]. Allow either shift at every
prefix, even for the same input. Propagate phase and slot domains forward
and backward for up to three rounds. Only empty domains or failed necessary
tests exclude. Supersets preserve all actual solutions. The wrap gap is
maximal after translation, allowing ties. For even-even advances both
parities must be used since all 82 slots appear. Translate each side
independently by even amounts and exchange the sides by adding one.
The audit counts layouts independently by inclusion-exclusion on gaps.

The bfs variant uses that reduction and breadth-first ordering. The dist
variant checks parity capacity on returns for even-even shifts, partial
union sizes, singleton collisions and coverage. The split variant also
requires a bipartite matching and branches over eight early prefix-node
choices. For returns of length at most 15 a unique endpoint displacement
forces every intervening shift, since the order of b-a is at least 41.
Passes are unresolved. Timeouts give no bound at that cap.

## Checks and budget

Compile hold2_walk, bfs, dist and split C sources into tmp by basename
using Zig cc -O3 -march=native. Run hold2_trials.py for walk and the
corresponding Python drivers for the others, then hold2_general.py.
Per-job ceilings were 60, 90, 55 and 75 seconds respectively. All 83
generated physical keys passed the supplied-set filters including split.
The even subset additionally checked independent translations. These are
soundness checks, not blind recovery. The small oracle checks enumerator
counts. Results and SHA-256 hashes are in hold2_general.json and per-key
hashes in the driver JSON files. No ranking or null signal claim.

## Result

78 pairs require at least seven inputs. The other five require at least six,
with K=6 timed out for (0,1), (27,28), (39,41), (40,41), (81,1).
These are floors only. No new exclusion at K=37.

# N669: full-corpus transport and occupancy propagation

The D33/S8/K41 example survives this stronger necessary-condition test.
No physical key, plaintext or cipher compatibility witness is supplied.

Use83 distinct cards and an arbitrary common initial deck. Input h in0..40
reads h,swaps h/h+33,then rotates right8. Raw0 external; retained t=raw t+1.
All nine panels/1036 raw cells/1027 retained cells were loaded. The three
primary trimmed repeated-input hypotheses remain assumptions, with untied
entries: raw E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105]. Only offsets1..L-1 share inputs.

Relative card maps from these words identify physical state/card positions
at aligned frames1..L. Unioning them leaves32,223 variables from33,772 live
state/card positions, with1549 observed-map links,32,222 binary constraint
pairs and901 occupancy cliques on918 ciphertext-prefix edges. Intersect
multiple constraints on one pair and require diagonals on self-pairs. Alternate
binary arc consistency with exact matching/SCC AllDifferent edge filtering.
Other-card transitions still allow a possible partner move independently of
which actual head is selected; this is a necessary relaxation, not full physics.

The full target reaches a fixed point in18 rounds/40.085 seconds. Allowed
class/position pairs fall2,639,985 to2,609,803, with zero singleton classes.
No empty domain or Hall failure. These counts do not estimate solution count,
key entropy, plaintext ambiguity, or a success probability. No timeouts occurred.
No keys were fit, so there is no predictive holdout; all target data was already
exposed. Equal budgets600 seconds per propagation call; no parameter/selection
search. No native CP-SAT or SMT solver was invoked.

Controls: all402 small nonempty-domain matching graphs agree with exhaustive
injective-assignment edge supports; all30,960 keys of12 tiny cipher fixtures
enumerated and all15 valid keys preserved. Full previously exposed physical
sources668000 and667000 retain every known physical class position and converge
in27.154/26.964 seconds. These are soundness controls, not source recovery.

Independent audit rebuilds word maps and quotient components, uses BFS matching
and a Tarjan SCC hub construction rather than producer augmenting DFS plus
Kosaraju/free-value reachability, and replays literal rotating decks. It exactly
reproduces both controls' and target's final domain hashes/counts. PASS.

## Exploratory graph inventory after evaluation

A separate script checks graph counts against both independent builders. The
binary graph has15 components and cycle rank14. Leaf peeling leaves5124 nodes
and5137 links. Compressing degree-two paths leaves25 junctions and38 paths,
of37..332 edges each; there are no separate pure degree-two cycles or self-edges.
This is a possible route to an exact binary-loop consistency calculation.
No relation composition, cycle-kernel fitting or physical key was performed
here. Ignoring the removed occupancy cliques would still be a relaxation.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Full retained input:558eeb3c6b462d87407518f3063bafbeabcc5a57fcb4e3b44a0e3a9adef903b6
- Final target domains:d97cf8359dc6dd745e5c1567da0175dbc62ac43600458d23ac133718cf45c73f
- Receipt:c9a2e77dbf41700cf086c2fdfc7fff89b8a088ef3c915e5b6c61747de4ebdb36
- Audit code:9c6f9dfd85b0a83dfa662c86dd5b49bb7656d7fcd262e6604069fd4d02a55962
- Graph inventory code:1e89a9e99a7cdb3e3ff8b78980e65155a36b7a0646076e75cdd5ad8bc70a55f3

Receipt pins all producer/control/preflight/target/source/plan/helper inputs.
Graph report pins both independent builders and its own code. Reproduce:

```text
uv run --no-project python -B experiments/naugam_transport_hall/audit.py
uv run --no-project python -B experiments/naugam_transport_hall/graph_profile.py
```

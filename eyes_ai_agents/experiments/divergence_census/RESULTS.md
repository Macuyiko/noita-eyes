# N1133: divergence census across the two isomorph clusters

Retrospective descriptive analysis of exposed data (`data/corpus.json`,
SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`).
Zero-based, header-inclusive, half-open; positions on the first-named panel.
Windows and offsets were selected earlier (N1056, N1132). No cipher, alphabet,
language or plaintext premise.

Command: `uv run --no-project python -B experiments/divergence_census/run.py`
(output in `result.json`).

## Question

N1132 found that all three Cluster-2 relations change at W4[67]. Does every
divergence point inside a cluster look like that, with all members changing at once,
or do single panels also split off while the others stay locked?

## Observations

Literal opening tree (first differing body position):

| Position | Group | Branches |
|---|---|---|
| 3 | all nine | {E1,W1,E2} / {W2,E3,W3,E4,W4,E5} |
| 6 | W2,E3,W3,E4,W4,E5 | {E3,E4,W4,E5} / {W2} / {W3} |
| 10 | E3,E4,W4,E5 | {E3} / {E4,W4,E5} |
| 21 | E4,W4,E5 | three distinct symbols |
| 25 | E1,W1,E2 | three distinct symbols |

Divergence points inside the clusters:

| Point | What changes | Kept partners | Triangle closure |
|---|---|---|---|
| Cluster 1 exit, pos 25 | all three diverge at the same cell | n/a (identity before) | n/a |
| Cluster 2 exit, pos 21 | all three diverge at the same cell | n/a | n/a |
| Cluster 1, about E1[50..58] | all three offsets change: E1/W1 0 to +2, W1/E2 +5 to +10, E1/E2 +5 to +12 | 0 in every pair | 6/6 before, 17/17 after |
| **Cluster 2, about E4[38..56]** | **only E4 changes**: E4/E5 0 to +1, E4/W4 +1 to +2; **W4/E5 stays one bijection over W4[34:67)** | 0 in both changing pairs | 10/11 before, 16/16 after |
| Cluster 2, W4[67] (N1132) | all three relations change; E4/E5 without an offset change | 0, 0, 1 of 3–5 | 16/16 before, 25/25 after |

The Cluster-1 forced break ranges (end of piece 1 / start of piece 2) are E1/W1
E1[50..59]/[58..67], E1/E2 E1[45..50]/[53..58], W1/E2 W1[52..57]/[60..65].
Cluster-2 E4 junction: E4/E5 E4[38..48]/[46..56], E4/W4 E4[38..46]/[46..54].

The E4 junction is a single-panel event inside a cluster. E4 shifts by one
against both partners and loses every shared partner, while W4 and E5 stay
locked by one bijection straight through it. This is the behaviour N1132 expected
for a one-panel event, and it is observed in the same cluster about 20 cells
before W4[67]. At W4[67], by contrast, the "uninvolved" pair E4/E5 does not stay
locked. Its before-triangle has one disagreement (10/11), so the three relations
are not perfectly coherent there.

## Reading (model-conditional, not established)

Within the right-update permutation-state class described in N1132, both kinds
of event occur. There are slots where every member takes different moves (both
cluster exits, Cluster 1 about E1[50..58] with W1 +2 and E2 +7 relative to E1,
and Cluster 2 at W4[67]), and one place where only E4 deviates (about E4[38..56],
E4 one cell shorter). The E4 junction is an internal control. It shows that the
data do keep an uninvolved pair locked through a one-panel event, which makes
the E4/E5 change at W4[67] harder to dismiss as an artefact of the method.

This is mostly a reorganization of known structure (opening hierarchy, N1056
offsets). The inferred items are the E4/E5 change at W4[67] and the uninvolved
W4/E5 lock at the E4 junction. They do not discriminate between mechanisms in
that class, and no significance is claimed.
The stutter-like E1/W1 bursts after position 25 (N770/N775) are not separated
into slots here.

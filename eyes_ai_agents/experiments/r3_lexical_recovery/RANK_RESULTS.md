# Blind opening-word ranking for R3

Neither search ordering put the source opening in its shortlist on any of four
fresh synthetic controls. All controls use known Mongean trigger and stride 31,
an arbitrary common starting deck, space at input 0 and a fixed a–z mapping.
Seven panels supply 795 training body cells. W4 and E5 reserve 232. The synthetic
generator and its English lexicon are shared with N1165. The source openings
and chart were used for evaluation only. Raw position zero is external in this
model. All 1,036 corpus symbols were loaded to obtain the panel lengths.

| Ranking method | Fixture seed | Admissible E1 openings | After local checks | True rank | Score tie range | Dictionary-only rank |
|---|---:|---:|---:|---:|---:|---:|
| Local option counts | 116502 | 3,772 | 1,928 | 942 | 938–974 | 207 |
| Local option counts | 116503 | 3,906 | 2,349 | 1,986 | 1,984–1,999 | 207 |
| Joint depth after at most 64 nodes | 116504 | 3,904 | 3,285 | 300 | 284–358 | 448 |
| Joint depth after at most 64 nodes | 116505 | 3,906 | 3,774 | 1,660 | 1,584–2,091 | 768 |

The dictionary ranks use the same surviving sets as the tested rankings.
The local method sorts by the product of capped compatible word counts in
three frontiers. Both controls had two distinct non-E1 opening groups. The
first eight candidates per control yielded zero complete chart candidates.

Joint lookahead completed the shallow census on both fixtures in 92.5 and
149.5 seconds, using 86,909 and 200,097 expanded nodes. It exhausted 2,441
and 1,170 of the surviving opening branches without a chart. The remaining
844 and 2,604 branches hit the 64-node cap. Deeper probes of the twelve
highest-ranked choices per fixture also yielded zero complete charts, with
best peaks of 96 and 112 fitted cells. Some of those deeper probes capped.

The bounded joint search can rule out many specific openings under the fixed
model. Its peak depth still misses the true seeds by a wide margin. The two
ranking approaches use different synthetic draws and these ranks do not
estimate a head-to-head performance difference. Neither passed its own gate,
so both real rule settings stayed sealed.

The [local plan](RANK_PLAN.md) and [joint plan](JOINT_PLAN.md) pin the methods
and budgets. Run `rank.py 2`, `rank.py 3`, `joint.py 4`, `joint.py 5`, then
`rank_audit.py` with `uv run --no-project python -B` from this directory. The run receipts pin
the input and code hashes and retain the generated fixture tapes and keys.
The [audit receipt](rank_audit.json) verifies 4,108 synthetic body cells and
14,737 recorded opening assignments and ranks. Each run also checked 16
lexicon-enumeration tables against the independent per-word implementation.

# A known landing-skip codebook does not yield the ring from random starts

The objective counts invalid emissions in the full planted trace
under one shared ring and the known true codebook. Positions 0 and 1
are fixed to labels 17 and 36. Sixteen parallel-tempering replicas
ran with a fixed proposal budget and no plaintext equality ties.

| Plant | Start | Invalid emissions in best start | Invalid emissions after search | Exact ring positions |
| --- | --- | ---: | ---: | ---: |
| 0 | Random unanchored positions | 466 | 159 | 3 / 83 |
| 1 | Random unanchored positions | 463 | 142 | 2 / 83 |
| 0 | Generating ring with 24 labels moved | 217 | 0 | 83 / 83 |
| 1 | Generating ring with 24 labels moved | 196 | 0 | 83 / 83 |

The unhinted runs each used 16,777,216 proposals and reached the
round cap. The near-key diagnostic recovered the generating rings
and every original input code in 257,291 and 650,165 proposals
across replicas. That success used 59 correct label placements
at the start, including the anchors, and the true codebook. It
does not measure recovery with smaller hints or a hidden book.

A separate exact neighborhood check found no improving unanchored
swap for the first unhinted result. The second had one improving
swap among 3,240, reducing its errors from 142 to 141. The selected
rings were frozen before that retrospective check.

The audit independently recomputed all 8,416 saved endpoint
scores and checked exchange decisions, count limits, recovered
keys and full inputs. It did not replay every rejected proposal.
All 1,036 cells of both controls were used. The complete actual
corpus was loaded to verify the source shape and openings. The
Eyes was outside the planned fit. There is no actual compatibility,
exclusion, key or plaintext result from this experiment.

Exact hash and build details are in result.json, audit.json and
local.json. Coordinates are zero-based, header-inclusive and
half-open. All data were exposed.

# Painless one-worker and sixteen-worker comparison

Sixteen Painless Kissat workers resolved the archived H1-only ten-skip
landing-skip CNF in 5.205 seconds elapsed, versus 12.566 seconds with one
worker. Both returned the independently established UNSAT verdict.

| Workers | Elapsed seconds | Native seconds | Conflicts | Decisions |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 12.566 | 12.189 | 736,300 | 1,055,607 |
| 16 | 5.205 | 4.796 | 4,010,593 | 5,553,994 |

The sixteen-worker portfolio launched after 0.29 native seconds. All
sixteen workers recorded positive conflicts and decisions. Its sharer
recorded 31,402 clause broadcast selections. The one-worker arm used
the same Painless configuration and also kept the sharer enabled.
The observed 2.4-fold elapsed speedup covers one exposed CNF and
combines portfolio diversification and sharing.

Both worker counts passed the SAT smoke with clause-checked models and
returned the expected UNSAT result on the archived cap-two planted
case. Those controls check solver behavior. Planted key recovery
remains unresolved for the earlier N825 Naugam run. This trial adds
no cipher exclusion, key or plaintext. The full exposed Eyes corpus
underlies the unchanged benchmark formula. Coordinates are zero-based,
header-inclusive and half-open. The initial setup stopped on a
transcribed hash before any container ran. The corrected pin matches
the existing proof-check receipt.

Run commands, the image ID, exact hashes and native logs are archived
beside this report. The audit checked both controls, the existing
proof receipt for the hard CNF and every hard-case worker counter.

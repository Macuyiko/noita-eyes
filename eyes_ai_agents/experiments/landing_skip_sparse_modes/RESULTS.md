# The joint Eyes alignments need at least four distinct skipped landings

The skip-on-landing rule on an arbitrary shared ring cannot
satisfy all 93 proposed inside-window input equalities with at
most three distinct skipped trigrams in the tied windows. The
bound uses global unique decodability and all 1,009 emitted cells
to identify forced ordinary transitions. It applies to any codebook
size. The four-skip case reached the 45-second guard and remains
unresolved.

| Dataset | Proven impossible counts | First surviving linear assignment | True skips in tied windows |
| --- | --- | --- | --- |
| Plant 0 | 0–1 | 2 | 2 |
| Plant 1 | 0–2 | 3 | 3 |
| Eyes | 0–3 | Unknown | Unknown |

The count is distinct literal trigrams, so repeated appearances
of one skipped trigram count once. Every candidate skip supplies
a midpoint equation. For equal inputs, divide each endpoint
difference by two if that side skips and leave it unchanged
otherwise. All equations are over GF(83). When the combined
rows force two distinct labels to the same rank, the certificate
lists the exact linear combination. Any additional skips that repair
it must change at least one of the listed tie rows. Recursing on
those choices covers all assignments within the cap.

The audit independently checked the linear certificates and branch
coverage. For the Eyes cap of three, it verified all 1,017 visited
assignments in the proof. The four-skip run visited 4,822 assignments
before the guard. On both planted controls the first surviving
mode assignments are the true ones, independently verified by
full physical replay. The plants use 13 and 9 skips over the entire
trace, respectively. These two exposed controls establish recovery
of their sparse tied modes and do not establish a probability for
the Eyes bound.

All datasets contain 1,036 cells. Coordinates are zero-based,
header-inclusive and half-open. The input ties remain hypotheses.
The result does not exclude a shared ring with four or more skips,
or one that uses different input alignments. No Eyes key or plaintext
was recovered. Hashes and certificates are in result.json and
audit.json.

# Fitting only synchronized update times on the right is unresolved

This relaxes all right-hand head identities at once, not the left word,
the common reset or either panel's emitted ciphertext. At each right
tick both panels must trigger on head zero or both rotate after reading
some head from 1..36. In the latter case the two heads are independent.
All W4 right symbols are visible in this model test.

The search began with **21,397** N1184 private histories which had
already fitted or had not been excluded with W4 right values masked.
The old all-equal-right exclusions would not be valid starting filters
here and were not used. Zero of the 81 frozen opening example decks
replayed the relaxed full right word on Eyes. A fresh search, with the
chart allowed to change, classified private histories as follows:

| Pass | Rejected by completed search | Full physical fit | Capped | Skipped |
|---|---:|---:|---:|---:|
| 8,192 nodes/tape | 4,001 | 0 | 17,396 | 0 |
| 65,536 nodes/tape on undecided only | 13,705 | 0 | 3,691 | 0 |

Thus **3,691 histories remain UNKNOWN**, not possible keys and not a
family exclusion. The relabelled control ends with the identical ID
list. Both new physical controls retained the E5 tape and earlier W4
reads; substitute independently selected W4 ordinary heads while keeping
the exact right trigger flags. Full common keys were found at the first
cap, checked by card-position and physical-deck replays, with respectively
26 and 25 different right heads. This verifies the relaxed solver really
allows different heads. It is not an optimum mismatch count.

The single-card/two-frame projection requires the *same head* on the
left, the stipulated inserted W-only move, and then the same **flag** on
the right. For a right ordinary read the two tracked positions obey their
own capture rules separately. Global chart assignment and the whole
chronology are still required for a witness. The statistical unit in the
table is one 13+12-bit private flag pair; counts do not concern independent
English phrases or forecasts. All actual inputs were previously exposed.

`shape_survivors.u32.gz` contains the sorted unresolved IDs (uncompressed
little-endian uint32: high bits W4 private flags, low 12 E5 flags, least
significant bit earliest in each field). Reconstruct with `shape.py` and
`check_shape.py`, using `uv run --no-project python -B`. The audit replays
the controls, verifies archived status hashes, reconstructs the filtering
from N1182 and N1184 receipts, and checks renamed survivor IDs exactly.
`shape_audit.json` carries the hashes. No key or language for the Eyes.

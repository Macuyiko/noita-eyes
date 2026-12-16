# The local relations do not independently relabel the three eyes

All three registered primary local maps violate the Hamming-distance invariant
required by independent per-eye direction bijections and a permutation of
the three eye positions. This is an exact necessary-condition failure of this
visual relationship, not a plaintext or cipher-family exclusion.

The decisive examples fit in two lines each. Triples below are canonical
base5 digits, not decimal numbers; each digit is one eye-direction label.

| Aligned windows | Source pair | Destination pair | Differing eyes |
|---|---|---|---|
| E2[39:71] to E2[74:106] | 031, 211 | 132, 122 | 2 becomes 1 |
| E4[57:90] to E5[58:91] | 100, 123 | 101, 013 | 2 becomes 3 |
| E4[68:102] to W4[71:105] | 304, 004 | 223, 122 | 1 becomes 2 |

First example uses relative positions 0 and 1, second 0 and 1, third 0 and 2.
Absolute positions respectively E2[39],E2[40] versus E2[74],E2[75];
E4[57],E4[58] versus E5[58],E5[59]; and E4[68],E4[70] versus
W4[71],W4[73]. Coordinates zero-based, header-inclusive, half-open for windows.
There are 260/496, 312/528 and 349/561 violating position pairs. These counts
are descriptive; overlapping pairs are not independent replications.

Why this is decisive: a bijection on a coordinate preserves whether its two
values agree, and swapping coordinates preserves the total number of unequal
coordinates. Every permitted transformation therefore preserves the distance.
The tested family even permits arbitrary relabelling of the centred eye; it
contains the simpler fixed rotations/reflections of the direction symbols.

This does not say whether the passages share plaintext. It says that their
observed local substitutions cannot be explained by these fixed independent
eye transformations. Transformations coupling coordinates, varying within
the passage, or using other partitions remain outside the test. No additional
variant was introduced after evaluation.

All1,036 corpus cells loaded; only the three explicitly named windows queried.
All targets previously exposed. Six complete125-triple synthetic grid maps
pass before target evaluation, one per coordinate permutation; damaged copies
fail. These are labelled mechanics fixtures, not analysis-corpus replacements,
unknown-key recovery, a statistical null or a p-value. No language fitting.

Independent checker uses fixed-width base5 strings, verifies all actual pairs
and witnesses, regenerates the six synthetic transformations and damaged cases,
and binds current producer, plan, corpus and result hashes. Audit PASS.

Commands: `uv.exe run --no-project python -X utf8 -B experiments/eye_coordinate_maps/run.py`
and corresponding `check.py`. Exact input/code/result hashes in `audit.json`.
Corpus SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
No key, mechanism, language, plaintext or solution recovered.

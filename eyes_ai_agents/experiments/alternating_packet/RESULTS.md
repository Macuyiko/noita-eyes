# Alternating prefix-packet dealing: restricted initial keys excluded

The explicit rule in PLAN.md recovered the generating affine key in all
eight fresh plants and all 348 reserved input ranks in every plant.
For the actual corpus every affine key requires at least 80 distinct
input ranks over the training prefixes. No key meets the cap of 41.

| First packet operation | Raw0 handling | Eyes minimum support | Matched control minimum |
| --- | --- | ---: | ---: |
| Front | Included | 81 | 81 |
| Front | External | 80 | 81 |
| Back | Included | 81 | 81 |
| Back | External | 81 | 81 |

Each cell is an exhaustive scan of all 6806 keys
`deck[i]=(a*i+b) mod83`, nonzero a, with the same initial deck reset
for every panel. Any noncontiguous set of input ranks is allowed.
No plaintext ties, cribs, language model or alphabet of 26 is imposed.
The training interval in each panel is raw[external:floor(2*n/3)).
All 1036 corpus symbols are loaded; suffixes are decoded after freezing
the minimum-support key and do not select it. All target data had prior
exposure; this is retrospective model testing.

The one fixed archived control preserves each panel's symbol and directed
bigram counts. It receives exactly the same key enumeration. Its similar
result supplies no positive evidence for this rule on the Eyes.

An independent standard-library implementation constructs packet order
with list slices rather than inverse position tables. For every key in
all eight actual/control scans, it reproduces the first training-prefix
42nd-rank violation and the selected key's complete decoded sequence.
Thus the cap41 exclusion does not depend on Numba or its update table.
The last violation occurs at flattened index142; these flattened
indices concatenate the explicitly framed full panels, including reserved
suffixes. Corpus coordinates remain zero-based, header-inclusive,
half-open intervals. Detailed certificates and hashes are in audit.json.

The initial completed calculation failed to serialize NumPy integer
values. Explicit conversion to Python integers fixed receipt writing;
the deterministic calculation was rerun unchanged. No fit or model
parameter was changed in response to the actual results.

This excludes only the stated packet rule, framing choices, common-reset
affine initial ordering, and alphabet cap. An arbitrary initial deck,
different resets, another packet recipe or a larger alphabet remains
outside this exclusion. No cipher, plaintext or language is recovered.

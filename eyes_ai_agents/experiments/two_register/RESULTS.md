# Exact79-code minimum for reversible quadratic feedback

For the recurrence

```
c[t] = r*c[t-2] + a*c[t-1]^2 + b*c[t-1] + input[t] (mod83)
r in1..82; a,b in0..82
```

every one of the564898 coefficient triples requires at least79 distinct
input codes over the actual training prefixes. The bound is attained by
(r,a,b)=(15,9,34). It holds both when raw0/raw1 are visible primers and
when raw0 is external metadata and raw1/raw2 are visible primers. This
excludes a global input-code alphabet of size<=78 under the stated rule
and framing. The attaining coefficient tuple is a fitted minimum-support
example, not a recovered historical key or plaintext.

The nonlinear global-relabeling control has exact minimum80 under both
framings. A one-code difference from one control is not evidence favoring
the mechanism, a statistical test or a language signal.

## Scope

The state update is (x,y)->(y,r*x+a*y*y+b*y+p). Nonzero r gives the inverse
x=r^-1*(new_y-a*new_x^2-b*new_x-p), so reversibility is required and checked.
The previous two visible ciphertext symbols determine the current registers;
there is no unknown initial-deck or earlier-state parameter after the primers.
An additive constant is absorbed into the input-code translation. A global
affine numeric chart z=u*c+v is absorbed into the quadratic/linear feedback
coefficients and an affine relabeling of inputs, preserving support size.
Arbitrary nonlinear output charts, other quadratic terms, additional hidden
registers and arbitrary lookup feedback are outside the exclusion.

No plaintext alignments or language model are used. The cap concerns fixed
input codes, which may be noncontiguous. Use of79..83 codes, including a large
homophonic code alphabet, remains open. The model does not promise global
perfect isomorphism, so this test neither establishes nor refutes that
property of the Eyes. It is a separate simple reversible candidate.

## Calibration and exhaustive certificates

Three fresh37-code plants per framing recover their true coefficient triple
uniquely under the original cap41 screen. Every plant recovers all348 reserved
input codes. Complete minimum-support enumeration on all six returns37 and
the generating key. Known forward/backward state transitions and full physical
plant regeneration are independently checked.

The first screen enumerates every key and records its first42nd distinct
prefix code. Both actual and control have zero survivors in both framings.
Independent standard-library bit-mask implementations reproduce every key's
violation index and exact histogram/hash:2259592 key/framing/dataset checks.
All keys violate cap41 by W1 raw60 in the raw2 payload framing, and by W1
raw65 in the external-header/raw3 framing. The first two panels alone
therefore reject cap41; no suffix cell selects a key or repairs that result.

The stronger minimum search stops evaluating a key once it cannot improve
the current best complete support. Its final lower bounds are independently
certified by scalar replay of every key until the79th actual code or80th
control code occurs. The raw3 payload cells form a subset of the raw2 payload
cells, so these lower bounds also prove the raw2 lower bounds. Independently
decoded attaining keys verify the upper bounds in all four cases. The latest
lower-bound certificates occur at W4 raw70 for actual and E5 raw73 for control,
both within training. All four exact minima therefore agree by independently
checked lower and upper bounds; no optimality claim relies on the Numba search
alone.4096 independent affine-chart identity checks also pass.

## Data and limits

All1036 symbols are loaded from the sole data/corpus.json. The raw2 model
uses training raw[2:floor(2*n/3)); the raw3 model uses raw[3:floor(2*n/3)).
Remaining suffixes are348 cells total, with state carried continuously.
The external-header framing was separately frozen after the first exclusion
because the existing header possibility warrants it; original receipts were
not rewritten. No other framing sweep was conducted.

The control is a fixed, checked nonaffine bijection of all83 raw eye labels,
preserving all equality patterns, repeats, isomorphs and panel shapes. It
receives the same exhaustive coefficient budget. All target data was previously
exposed; the split is retrospective. Positions are zero-based, header-inclusive,
half-open intervals. Flattened certificate indices count only concatenated
training payload cells and include explicit raw-coordinate lookup arrays.

Commands: run.py, framing.py and minimum.py with uv numba; audit.py,
framing_audit.py and minimum_audit.py with standard-library Python. JSON
receipts carry exact input, code, plan and certificate hashes. No plaintext,
language, historical mechanism or puzzle solution is established.

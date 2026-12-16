# N63 — what the exact decision and projections prove

Everything below is conditional on the declared mechanism, not evidence that
Noita uses it. Raw labels, panel order, first symbols and source positions are
unchanged. Original positions are zero-based, header-inclusive, half-open.

## Constant and reflection gauges

For a clock `a*t*t+b*t+c`, replace `q(x)` by `(q(x)+c) mod 83`.
This is still a bijection, and leaves every output rank unchanged with `c=0`.
Consequently testing all bijections with zero constant loses no mechanism in
this model. It does not recover an independently identifiable original `c`.

If an output rank `r=(q(x)+a*t*t+b*t) mod 83` is in `[0:30)`, then
`29-r` is also in that interval. Setting `q'(x)=(29-q(x)) mod 83` and
`(a',b')=(-a,-b) mod 83` reflects each legal output rank. This is a bijection
between compatible keys for the two coefficient pairs, not equality of their
plaintext ranks. Since 83 is odd, only `(0,0)` is its own coefficient partner.
Thus 42 representatives with `a=0,b=0..41`, followed by 41*83 with
`a=1..41,b=0..82`, cover all 6,889 pairs in 3,445 disjoint reflection classes.
Only 3,403 representatives have nonzero quadratic coefficient; the 42 linear
ones check consistency with the older N27 exclusion at its larger window cap.

## Why matching is sufficient here, unlike N61/N62

For fixed coefficients define, for each raw label `x`,

```text
D[x] = intersection over every occurrence (panel,t) of x of
       {p in Z83 : (p+a*t*t+b*t) mod83 < 30}.
```

An unobserved label has the whole field as its domain. A complete compatible
`q` is exactly a selection of one value in each `D[x]`, with all selected values
distinct. A perfect matching in the label/position graph makes this selection;
with 83 labels and 83 positions it is a bijection. No additional shared phase
variables or unknown relation remains once `a,b` are fixed. Every source cell
then satisfies the model by definition of its label's domain.

An empty domain proves a contradiction even without the other labels. Retaining
only occurrences that strictly shrink it gives a short, source-grounded
certificate. If all domains are nonempty but matching fails, a Hall set `S`
with fewer than `|S|` positions in their domain union proves impossibility.
Both certificates rule out *every* bijection at these coefficients. A perfect
matching proves whole-model compatibility, not that the key is historical.

N61/N62 instead left unknown global phases and used matchings on necessary
projections. Those witnesses were not complete mechanical keys. N63's stronger
meaning is justified by fixing an explicit clock generator, not by renaming
those previous relaxation witnesses or upgrading their UNKNOWN results.

## Exact possible positions without enumerating 83! keys

Fix a perfect matching `M`, and let `owner(p)` be the raw label assigned to
position `p`. For every allowed edge `(x,p)`, form a directed edge
`x -> owner(p)`. An edge can be used in some perfect matching precisely when
its endpoints lie on a directed cycle (including the matched self edge).

For sufficiency, rotate `M` along that alternating cycle to include the edge.
For necessity, the symmetric difference between `M` and any perfect matching
containing the edge is a union of alternating cycles. Hence mutual reachability
of `x` and `owner(p)` is necessary and sufficient. The producer uses Tarjan SCCs;
the separate checker builds reachability with BFS. Small exhaustive matching
unions validate both against actual full assignments.

These are exact *pointwise* projections. They are not independent choices:
two labels may both support a position in different keys, but may not take it
simultaneously. A union of supported positions must never be spliced into one
purported key. Nor may outputs from different coefficients be so spliced.

## Prefix rank sets and full-source extension

The 688-cell prefix defines a coefficient-indexed version space. At any source
cell, map each supported position through its coefficient's phase and take the
union. Each rank in this set occurs under at least one complete prefix-compatible
key; no assertion that all pointwise choices occur in one joint plaintext follows.
The 348 suffix sets can be wholly inside `[0:30)`, partly inside, or disjoint.
These are numeric support diagnostics, not probabilities, characters or prose.
If the prefix has no compatible key, the sets are absent, not fabricated empty
predictions with a purported accuracy score.

The separately declared full extension re-intersects domains using all 1,036
cells, at prefix-surviving coefficients only. This is complete: any full key
would restrict to a prefix key. However, full extension is retrospective model
fitting, not prediction by one frozen historical key, and must not replace the
stored prefix version space or diagnostics. All target cells were previously
exposed. No genuinely unseen historical holdout is claimed.

## Scope of any eventual exclusion or compatibility

Every active window of size at most 30 can be translated into `[0:30)` and
its narrower support embedded there, with the translation absorbed into `q`.
Thus a rejection at cap 30 includes smaller contiguous windows under the same
shared-reset, fixed-bijective-wheel, ordinary-header, degree-at-most-two model.
It says nothing about larger or noncontiguous supports, panel-specific clocks,
feedback, different readings or non-polynomial clocks.

Every polynomial time clock over Z83 repeats at period 83, but the converse
need not have degree at most two. In fact every table on Z83 has a polynomial
representation of degree at most 82 by interpolation. Therefore rejecting N63
would not reject N62's free period-83 table or arbitrary polynomial degree.
Conversely compatibility in N63 supplies no language, authorial attribution or
meaning by itself. The complete solving objective still requires all of those
independent evidential distinctions, not just compatible numeric ranks.

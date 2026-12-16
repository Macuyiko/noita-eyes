# Exact balances and proof sweep for the common-reset two-step wheel

Use one arbitrary injective 83-symbol chart, one common reset,
and a contiguous K-slot read window. The controller can select
either step freely at each input. Keep exactly the N1081 scope:
both steps lie in [K,83-K], with no guessed input equalities or
language restrictions. Use the full 1,036 cells when raw 0 is
ordinary and the full 1,027 body cells otherwise. All are
previously exposed.

The exact integer model uses the cumulative number B of larger
steps on a ciphertext prefix. At depth t the anchor equals
t*a + B*(b-a) mod 83. Each read slot must be in [0,K) for its
shared chart coordinate. Every continuation of a literal prefix
uses the same anchor there. For each remaining N1081 pair use
its maximum legal width; failure there excludes all smaller
widths for the fixed pair.

Reversing the direction of the wheel reflects (a,b) to
(83-b,83-a) without changing the width or observations. The
variable change sends x to -x, q(c) to K-1-q(c), and p to K-1-p.
It fixes the zero anchor and maps allowed selectors bijectively.
Thus only one representative per reflected pair is needed.

| Framing | Representatives | Presolve rejections | Additional native rejections | Checked pairs including reflections |
|---|---:|---:|---:|---:|
| Ordinary raw 0 | 384 | 3 | 4 | 13 |
| External raw 0 | 507 | 13 | 4 | 33 |

The complete representative census used a 0.35-second cap per
case and stopped after presolve. It permits no active search
and gives no verdict for cases labeled UNKNOWN. The four
nonrejected representatives per framing with the fewest
retained chart positions each received up to 12 seconds and
16 workers. Some closed during presolve under that larger
budget. The control gate used two generated full histories
per framing with the same ciphertext prefix topology, 15 seconds
and 16 workers each. All four returned physically replayable
histories. None of the eight target probes yielded a chart.

Each native rejection has an independently checked DRAT proof
on the N1081 physical anchor CNF. That encoding uses the raw
corpus and physical step values without the numeric balance
constraint or domain pruning from CP-SAT. The initial proof
budget selected at most twelve cases per framing, then a
follow-up checked the remaining five external cases. Every
proof used at most 160,000 conflicts and a 60-second verifier
limit. The audit regenerates each CNF, checks proof and formula
hashes, and reruns drat-trim. The full proofs and formulas are
stored in compressed form.

These exclusions leave 735 ordinary and 961 external step pairs
unresolved. The symmetric pair (21,62), which the earlier
whole-corpus relaxation retained, is now excluded in both
framings. There is no target decryption or original key. In
particular the census provides little basis for ranking the
hundreds of capped or unsearched active cases. Coordinates are
zero-based, header-inclusive and half-open. No held-out
target prediction was performed.

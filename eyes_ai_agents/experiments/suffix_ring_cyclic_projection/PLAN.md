# Clockwise order projection of N933

For each N933 equal-jump pair, enumerate every cyclic order of its
distinct labels (at most six). An order gives positive integer arc
gaps summing to 83. Retain the order if some gap allocation makes
the two jumps equal after deletion of their respective middle label.
Enforce these restrictions in a shared linear order of active labels.
Each tie may use its own gap allocation, so this is a relaxation.

Use the same 30/31/32 inside-window equalities on both full exposed
N927 planted corpora and the full Eyes corpus. Check every generating
ring directly, and compare the projected predicate against exhaustive
positive-gap compositions for all two-triple coincidence patterns
and local orders on rings of sizes 2 through 8. A target UNSAT requires
an independently checked DRAT proof. A target SAT requires replay of
every projected constraint against the returned order and a literal
full-ring replay, with no assumption that the projected witness fits.

Use one Glucose4 attempt per case, 20 seconds each, with a 30-second
proof-check guard if necessary. Use the same encoding and budget on
both controls and target. Their whole datasets and tie locations are
exposed. This is a structural necessary-condition test, without a
plaintext hypothesis beyond the input ties or any holdout forecast.
Record exact corpus, source, key, code, formula and log hashes.
Raw zero-based, header-inclusive and half-open.

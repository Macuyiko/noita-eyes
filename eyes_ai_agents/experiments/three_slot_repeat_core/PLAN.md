# Locate a short E2 obstruction for the one-parent family

Reuse the N980 uncapped Boolean physical encoding verbatim. Keep the full
E2 body at raw [3:118) in the first phase. Use the frozen positive source
with its complete H1 word pinned and verify every clause and its physical
replay. Test the no-tie actual relaxation with a clause-checked model.

Test all 30 individual H1 offsets, in increasing order. If one excludes,
choose the earliest for certification and do not scan longer windows.
Otherwise test contiguous H1 ranges in increasing length then start
order, at most 96 additional trials, stopping on the first UNSAT. A
minimal-length claim requires SAT on all shorter contiguous ranges.
Retain any UNKNOWN explicitly. Glucose 4, up to 2s per discovery solve
in 500-conflict slices. Once an exclusion is located, independently
certify it with a 60s Glucose proof budget and DRAT checking against
the DIMACS formula.

Keeping that selected tie range, remove outer ciphertext flanks:
find the shortest containing suffix endpoint with raw start 3, then
the latest possible raw start with that endpoint. Use bisection via
monotonicity. This finds an endpoint-wise minimal interval only if
both one-cell trims are SAT. Full corpus is loaded, exposed and hashed.
State every crop explicitly. Answer any SAT relaxation with a Boolean
certificate, never as an 83-card physical witness from the uncapped
formula. For a positive physical control use the original fixed recipe.
All raw coordinates are zero-based, header-inclusive and half-open.

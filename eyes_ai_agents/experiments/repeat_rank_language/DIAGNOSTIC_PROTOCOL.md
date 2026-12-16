# Post-evaluation oracle diagnostic, no fitting

The N13 eight recovery outcomes have already been observed: all failed. Their
report, gate, model, budgets and keys remain unchanged. This diagnostic is
explicitly post-evaluation and cannot select or rescue a fit.

Using only the already-frozen synthetic examples and independently regenerated
true Q/F/plaintexts, compute the SAME scalar masked language objective for the
true map (sentinel0 set to missing). Compare it with the frozen selected map
and constant-letter baselines in both splits. Also compare the true plaintext
letter histogram at repeated-card positions with the histogram of all letters.
Report KL divergence to the same resource p1 under each selection, coverage and
first/repeat counts. No alternate objective, refitting, new seed or target
analysis. These oracle values are failure diagnostics, never predictions or
evidence of a Noita mechanism. Record exact report/checker/protocol hashes and
save a separate result so N13's original failed gate is not overwritten.

# Locate a smaller contradiction in the ruled-out placement

Keep the frozen E5 source placement and use the raw-3 view, so any
subwindow contradiction also applies to the raw-1 view. Run exact chart
and entry-deck feasibility at nested prefix lengths 12, 24, 36, 48, 60,
84 and full length, stopping at the first proven infeasible prefix.
Binary search between a proved fit and that exclusion. Then trim as many
starting cells as exact checks permit while preserving the same final
cell, and test both immediate trims of the resulting interval. A local
fit is checked by replay. Caps interrupt that boundary search and do
not imply a minimum. Use 16 workers and at most 12 seconds per solve.

For the reduced interval independently synthesize candidate attachment
charts with a position-by-position permutation model, rather than the
marked-card and inverse-root model. Start the deck in identity order and
compare the entire equality pattern of the emitted slots. Initial deck
labels are free, so equality patterns suffice. If the direct model also
proves infeasibility, retain both receipts. All inputs are retrospective.

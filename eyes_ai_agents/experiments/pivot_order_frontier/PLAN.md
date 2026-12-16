# Cross-panel frontier propagation for the shared-order model

Same cipher premises as failed N644: supplied arbitrary pair chart,
13 cards, common initial deck, forward left-card-to-pivot three-cycle,
all66 heads and5 static auxiliaries, no plaintext ties or language.
This changes inference, not the cipher model, and does not rewrite N644.

At each DFS state retain the current symbolic slots and next pair index
for every training panel plus one shared transitive initial-slot order.
Compute each panel's currently legal orientations, including next-pair
pivot avoidance and order-cycle checks. Reject if any unfinished panel
has no legal next orientation. Advance the panel with fewest orientations;
break ties by least progress then panel index. Thus common-order evidence
propagates between resets before completing any one panel.

Budgets unchanged from N644:200000 DFS nodes and60 seconds per trial,
first witness only. UNKNOWN is not exclusion. No retries/cap increase.
Four fresh sources645000..3, exactly N644's frozen generator distribution
and train673/reserve363 split; first key frozen before reserve decoding.
All four must recover exact reserve input codes to admit later actual
numeric-chart search. Even success only calibrates known-chart common-
reset recovery, not blind arbitrary-chart inference or Eyes plaintext.

Checks: replay N644's already-exposed60 tiny oracle cases plus fresh
small physical positive traces, compare against independent exhaustive
initial decks, independently regenerate four sources and replay keys.
No actual target fit in this experiment. All1036 target data historically
exposed, loaded for lengths only. Raw zero-based/header-inclusive/half-open.
Source/input/key/producer/dependency hashes recorded. All failures retained.

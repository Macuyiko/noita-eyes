# Test rare-label clock resets

Test delimiter sets {0}, {27}, and {0,27}, separately, under both
raw reset origins. A delimiter is a reserved input code that
outputs its own label and resets the clock to phase zero. Only
ordinary cells advance time. The remaining 82 or 81 labels
occupy one shared full cycle, so an ordinary read cannot emit
a delimiter. This yields a reversible cipher for any allowed
ordinary read-head set. There are no plaintext alignments.

Test total alphabet ceilings 41, 46 and 50, including one
code per reserved delimiter. Exhaustion excludes only the
stated model. Capped widths remain open. Use the exact N1229
rank-union engine with 2 billion placement tests or 65 seconds
per query. Also exhaust the five densest translated patterns
for a direct lower bound. The fixed 96-start matching heuristic
gives compatible upper witnesses. Compare each target against
two preserved-reset controls with known scattered read heads.
All nine rows are modeled, with explicit raw-0/raw-1 offsets.
The target was previously exposed. No language or marker
identification claim.
